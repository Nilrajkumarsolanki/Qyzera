/* ThePixtool shared app helpers.
   Rules: 100% browser-side, RAM only. No localStorage/sessionStorage/IndexedDB/cookies. No APIs. */
(function () {
  'use strict';

  var V = '/assets/js/vendor/';
  var LIBS = {
    'pdf-lib':        { url: V + 'pdf-lib.min.js',                       global: 'PDFLib' },
    'pdfjs':          { url: V + 'pdf.min.js',                     global: 'pdfjsLib',
                        after: function () {
                          pdfjsLib.GlobalWorkerOptions.workerSrc = V + 'pdf.worker.min.js';
                        } },
    'jszip':          { url: V + 'jszip.min.js',                           global: 'JSZip' },
    'qrcode':         { url: '/assets/js/vendor/qrcode.min.js',                                global: 'QRCode' },
    'heic2any':       { url: V + 'heic2any.min.js',                      global: 'heic2any' },
    'image-compress': { url: V + 'browser-image-compression.js', global: 'imageCompression' },
    'jspdf':          { url: V + 'jspdf.umd.min.js',                        global: 'jspdf' },
    'html2pdf':       { url: V + 'html2pdf.bundle.min.js',           global: 'html2pdf' },
    'fabric':         { url: V + 'fabric.min.js',                          global: 'fabric' }
  };

  var loaded = {};   // in-memory only

  function loadLib(name) {
    if (loaded[name]) return loaded[name];
    var def = LIBS[name];
    if (!def) return Promise.reject(new Error('Unknown library: ' + name));
    loaded[name] = new Promise(function (resolve, reject) {
      var s = document.createElement('script');
      s.src = def.url;
      s.async = true;
      s.crossOrigin = 'anonymous';
      s.onload = function () {
        try { if (def.after) def.after(); } catch (e) { /* worker set failure is not fatal */ }
        resolve(window[def.global]);
      };
      s.onerror = function () { delete loaded[name]; reject(new Error('Could not load ' + name + ' (network?)')); };
      document.head.appendChild(s);
    });
    return loaded[name];
  }

  function waitForGlobal(globalName, timeoutMs) {
    var start = Date.now();
    return new Promise(function (resolve, reject) {
      (function check() {
        if (window[globalName]) return resolve(window[globalName]);
        if (Date.now() - start > (timeoutMs || 15000)) return reject(new Error(globalName + ' did not load'));
        setTimeout(check, 60);
      })();
    });
  }

  function loadLibAndGlobal(name) {
    var def = LIBS[name];
    return loadLib(name).then(function () { return waitForGlobal(def.global); });
  }

  function formatBytes(bytes) {
    if (bytes === 0) return '0 KB';
    if (bytes < 1024) return bytes + ' B';
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(bytes < 10240 ? 1 : 0) + ' KB';
    return (bytes / (1024 * 1024)).toFixed(2) + ' MB';
  }

  function downloadBlob(blob, filename) {
    var url = URL.createObjectURL(blob);
    var a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    // iOS Safari and in-app browsers sometimes ignore a.download; open the
    // file in a new tab so the user can use "Save to Files" instead.
    if (/iP(hone|ad|od)/.test(navigator.userAgent)) {
      setTimeout(function () { try { window.open(url, '_blank'); } catch (e) {} }, 400);
      setTimeout(function () { URL.revokeObjectURL(url); }, 60000);
      return;
    }
    setTimeout(function () { URL.revokeObjectURL(url); }, 4000);
  }

  function setStatus(el, text, kind) {
    if (!el) return;
    el.textContent = text || '';
    el.className = 'status' + (kind ? ' ' + kind : '');
  }

  function wireDropzone(zone, opts, onFiles) {
    var input = document.createElement('input');
    input.type = 'file';
    input.multiple = opts.multiple !== false;
    if (opts.accept) input.accept = opts.accept;
    input.style.display = 'none';
    zone.appendChild(input);
    zone.addEventListener('click', function () { input.value = ''; input.click(); });
    zone.addEventListener('dragover', function (e) { e.preventDefault(); zone.classList.add('drag'); });
    zone.addEventListener('dragleave', function () { zone.classList.remove('drag'); });
    zone.addEventListener('drop', function (e) {
      e.preventDefault();
      zone.classList.remove('drag');
      var files = Array.prototype.slice.call(e.dataTransfer.files || []);
      if (files.length) onFiles(files);
    });
    input.addEventListener('change', function () {
      var files = Array.prototype.slice.call(input.files || []);
      if (files.length) onFiles(files);
    });
    return input;
  }


  // Idle prefetch: tools declare their libraries in window.FWT_PRELOAD and we
  // warm the browser cache while the user is still picking a file, so the
  // first action does not wait on a multi-megabyte download.
  function idlePreload() {
    var list = window.FWT_PRELOAD || [];
    list.forEach(function (name) {
      var def = LIBS[name];
      if (!def || loaded[name]) return;
      var l = document.createElement('link');
      l.rel = 'preload';
      l.as = 'script';
      l.href = def.url;
      l.crossOrigin = 'anonymous';
      document.head.appendChild(l);
    });
  }
  if ('requestIdleCallback' in window) {
    requestIdleCallback(idlePreload, { timeout: 2500 });
  } else {
    setTimeout(idlePreload, 1500);
  }

  window.FWT = {
    loadLib: loadLibAndGlobal,
    formatBytes: formatBytes,
    downloadBlob: downloadBlob,
    setStatus: setStatus,
    wireDropzone: wireDropzone
  };
})();
