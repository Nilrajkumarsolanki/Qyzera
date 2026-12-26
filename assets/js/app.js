/* FreeWorkTools shared app helpers.
   Rules: 100% browser-side, RAM only. No localStorage/sessionStorage/IndexedDB/cookies. No APIs. */
(function () {
  'use strict';

  var CDN = 'https://cdn.jsdelivr.net/npm/';
  var LIBS = {
    'pdf-lib':        { url: CDN + 'pdf-lib@1.17.1/dist/pdf-lib.min.js',                       global: 'PDFLib' },
    'pdfjs':          { url: CDN + 'pdfjs-dist@3.11.174/build/pdf.min.js',                     global: 'pdfjsLib',
                        after: function () {
                          pdfjsLib.GlobalWorkerOptions.workerSrc = CDN + 'pdfjs-dist@3.11.174/build/pdf.worker.min.js';
                        } },
    'jszip':          { url: CDN + 'jszip@3.10.1/dist/jszip.min.js',                           global: 'JSZip' },
    'qrcode':         { url: CDN + 'qrcode@1.5.3/build/qrcode.min.js',                         global: 'QRCode' },
    'heic2any':       { url: CDN + 'heic2any@0.0.4/dist/heic2any.min.js',                      global: 'heic2any' },
    'image-compress': { url: CDN + 'browser-image-compression@2.0.2/dist/browser-image-compression.js', global: 'imageCompression' },
    'jspdf':          { url: CDN + 'jspdf@2.5.2/dist/jspdf.umd.min.js',                        global: 'jspdf' },
    'html2pdf':       { url: CDN + 'html2pdf.js@0.10.2/dist/html2pdf.bundle.min.js',           global: 'html2pdf' },
    'fabric':         { url: CDN + 'fabric@5.3.0/dist/fabric.min.js',                          global: 'fabric' }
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

  window.FWT = {
    loadLib: loadLibAndGlobal,
    formatBytes: formatBytes,
    downloadBlob: downloadBlob,
    setStatus: setStatus,
    wireDropzone: wireDropzone
  };
})();
