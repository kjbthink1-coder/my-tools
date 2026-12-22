/* ============================================================
   crop.js - 올인원 여권 · 증명사진 스튜디오 엔진
   - 12종 글로벌 공식 규격 프리셋 + px / cm(300DPI) 직접 지정
   - 외교부/대사관 공식 얼굴 비율 SVG 오버레이 + 키보드 미세이동 + 줌
   - 회전(-90/+90/좌우반전/수평 -15~+15°), 밝기/대비/채도, 자동 밝기
   - 스마트 배경 정리 (상단/좌/우 연결 BFS Flood-Fill + 소프트 페더링)
   - 실시간 최종 미리보기 + 반려 방지 자가진단 4항목
   - 목표 용량(KB) 이진 탐색 자동 맞춤 + 300 DPI JFIF 헤더 패치
   - 4×6 인화지(1200×1800px, 300DPI) 자동 다중 배치판 & 인쇄/PDF
   ============================================================ */
(function (root) {
  "use strict";

  var PRESETS = {
    passport: {
      key: "passport", name: "한국 여권·정부24", sizeLabel: "3.5×4.5cm", w: 413, h: 531, maxKB: 500,
      headTop: 0.08, chinBot: 0.84, eyeLine: 0.44, faceLabel: "정수리~턱 3.2~3.6cm (71~80%)", bgRecommend: "#ffffff"
    },
    idcard: {
      key: "idcard", name: "주민등록·운전면허", sizeLabel: "3.5×4.5cm", w: 413, h: 531, maxKB: 500,
      headTop: 0.08, chinBot: 0.84, eyeLine: 0.44, faceLabel: "정수리~턱 3.2~3.6cm", bgRecommend: "#ffffff"
    },
    resume: {
      key: "resume", name: "이력서·반명함판", sizeLabel: "3.0×4.0cm", w: 354, h: 472, maxKB: 300,
      headTop: 0.09, chinBot: 0.80, eyeLine: 0.42, faceLabel: "머리~어깨 균형 배치", bgRecommend: "#f0f2f5"
    },
    us_visa: {
      key: "us_visa", name: "미국 비자 DS-160", sizeLabel: '5.1×5.1cm (2×2")', w: 600, h: 600, maxKB: 240,
      headTop: 0.09, chinBot: 0.72, eyeLine: 0.38, faceLabel: "머리 50~69% · 눈 높이 56~69%", bgRecommend: "#ffffff"
    },
    cn_visa: {
      key: "cn_visa", name: "중국 비자", sizeLabel: "3.3×4.8cm", w: 390, h: 567, maxKB: 120,
      headTop: 0.08, chinBot: 0.78, eyeLine: 0.42, faceLabel: "머리 2.8~3.3cm · 귀 노출", bgRecommend: "#ffffff"
    },
    jp_visa: {
      key: "jp_visa", name: "일본 비자", sizeLabel: "4.5×4.5cm", w: 531, h: 531, maxKB: 300,
      headTop: 0.10, chinBot: 0.82, eyeLine: 0.45, faceLabel: "머리 3.2~3.6cm · 정방형", bgRecommend: "#ffffff"
    },
    eu_visa: {
      key: "eu_visa", name: "유럽·영국·호주", sizeLabel: "3.5×4.5cm", w: 413, h: 531, maxKB: 500,
      headTop: 0.09, chinBot: 0.82, eyeLine: 0.44, faceLabel: "머리 3.2~3.6cm · 흰 배경", bgRecommend: "#ffffff"
    },
    ca_visa: {
      key: "ca_visa", name: "캐나다 비자", sizeLabel: "5.0×7.0cm", w: 591, h: 827, maxKB: 500,
      headTop: 0.10, chinBot: 0.62, eyeLine: 0.36, faceLabel: "머리 3.1~3.6cm · 여백 넉넉", bgRecommend: "#ffffff"
    },
    exam: {
      key: "exam", name: "공무원·자격증·토익", sizeLabel: "3.0×4.0cm", w: 354, h: 472, maxKB: 200,
      headTop: 0.09, chinBot: 0.82, eyeLine: 0.43, faceLabel: "정면 얼굴 중심 배치", bgRecommend: "#ffffff"
    },
    csat: {
      key: "csat", name: "수능·대학입시 원서", sizeLabel: "3.5×4.5cm", w: 413, h: 531, maxKB: 200,
      headTop: 0.08, chinBot: 0.84, eyeLine: 0.44, faceLabel: "정수리~턱 71~80%", bgRecommend: "#ffffff"
    },
    profile: {
      key: "profile", name: "SNS·링크드인 1:1", sizeLabel: "1:1 정방형", w: 600, h: 600, maxKB: 500,
      headTop: 0.10, chinBot: 0.78, eyeLine: 0.40, faceLabel: "중앙 자유 배치", bgRecommend: "none"
    },
    custom: {
      key: "custom", name: "직접 지정", sizeLabel: "px / cm 입력", w: 0, h: 0, maxKB: 500,
      headTop: 0.08, chinBot: 0.82, eyeLine: 0.43, faceLabel: "사용자 지정 비율", bgRecommend: "#ffffff"
    }
  };

  function cmToPx300(cm) {
    var val = Number(cm);
    if (!isFinite(val) || val <= 0) return 413;
    return Math.max(16, Math.round((val / 2.54) * 300));
  }

  function computePrintSheetLayout(photoW, photoH, sheetW, sheetH, gap, margin) {
    var swBase = sheetW || 1800;
    var shBase = sheetH || 1200;
    var gBase = typeof gap === "number" ? gap : 24;
    var mBase = typeof margin === "number" ? margin : 36;

    var spacerOptions = [
      { gap: gBase, margin: mBase },
      { gap: 20, margin: 24 },
      { gap: 6, margin: 6 },
      { gap: 0, margin: 0 }
    ];
    var orientations = [
      { sheetW: swBase, sheetH: shBase, orientation: swBase >= shBase ? "landscape" : "portrait" },
      { sheetW: shBase, sheetH: swBase, orientation: shBase > swBase ? "landscape" : "portrait" }
    ];

    var best = null;
    for (var s = 0; s < spacerOptions.length; s++) {
      var sp = spacerOptions[s];
      for (var o = 0; o < orientations.length; o++) {
        var ori = orientations[o];
        var usableW = ori.sheetW - sp.margin * 2;
        var usableH = ori.sheetH - sp.margin * 2;
        if (usableW < photoW || usableH < photoH) continue;
        var cols = Math.floor((usableW + sp.gap) / (photoW + sp.gap));
        var rows = Math.floor((usableH + sp.gap) / (photoH + sp.gap));
        var count = cols * rows;
        if (count <= 0) continue;
        var totalW = cols * photoW + (cols - 1) * sp.gap;
        var totalH = rows * photoH + (rows - 1) * sp.gap;
        var candidate = {
          sheetW: ori.sheetW,
          sheetH: ori.sheetH,
          orientation: ori.orientation,
          cols: cols,
          rows: rows,
          count: count,
          gap: sp.gap,
          margin: sp.margin,
          startX: Math.round((ori.sheetW - totalW) / 2),
          startY: Math.round((ori.sheetH - totalH) / 2),
          photoW: photoW,
          photoH: photoH
        };
        if (!best || candidate.count > best.count || (candidate.count === best.count && (candidate.gap + candidate.margin) > (best.gap + best.margin))) {
          best = candidate;
        }
      }
    }

    if (!best) {
      return {
        sheetW: swBase, sheetH: shBase, orientation: "landscape",
        cols: 1, rows: 1, count: 1, gap: 0, margin: 0,
        startX: Math.round((swBase - photoW) / 2),
        startY: Math.round((shBase - photoH) / 2),
        photoW: photoW, photoH: photoH
      };
    }
    return best;
  }

  function patchJpegDpiBytes(bytes, dpi) {
    var targetDpi = dpi || 300;
    if (!bytes || bytes.length < 4 || bytes[0] !== 0xFF || bytes[1] !== 0xD8) {
      return bytes;
    }
    var hi = (targetDpi >> 8) & 0xFF;
    var lo = targetDpi & 0xFF;

    // SOI 직후 APP0 JFIF 탐색
    var offset = 2;
    while (offset + 4 < bytes.length) {
      if (bytes[offset] !== 0xFF) break;
      var marker = bytes[offset + 1];
      if (marker === 0xDA || marker === 0xD9) break; // SOS / EOI
      if (marker === 0xE0 && offset + 18 <= bytes.length) {
        // Check "JFIF\0"
        if (bytes[offset + 4] === 0x4A && bytes[offset + 5] === 0x46 && bytes[offset + 6] === 0x49 && bytes[offset + 7] === 0x46 && bytes[offset + 8] === 0x00) {
          var copy = new Uint8Array(bytes);
          copy[offset + 11] = 1;  // units: dots per inch
          copy[offset + 12] = hi; // Xdensity hi
          copy[offset + 13] = lo; // Xdensity lo
          copy[offset + 14] = hi; // Ydensity hi
          copy[offset + 15] = lo; // Ydensity lo
          return copy;
        }
      }
      var segLen = (bytes[offset + 2] << 8) | bytes[offset + 3];
      if (segLen < 2) break;
      offset += 2 + segLen;
    }

    // APP0 없으면 SOI 직후에 표준 18바이트 JFIF APP0 세그먼트 삽입
    var jfif = new Uint8Array([
      0xFF, 0xE0, 0x00, 0x10,
      0x4A, 0x46, 0x49, 0x46, 0x00, // "JFIF\0"
      0x01, 0x02,                   // version 1.02
      0x01,                         // units: DPI
      hi, lo,                       // Xdensity
      hi, lo,                       // Ydensity
      0x00, 0x00                    // thumbnail 0x0
    ]);
    var out = new Uint8Array(bytes.length + jfif.length);
    out.set(bytes.subarray(0, 2), 0);
    out.set(jfif, 2);
    out.set(bytes.subarray(2), 2 + jfif.length);
    return out;
  }

  function analyzeBackgroundLuma(rgbaData, width, height) {
    if (!rgbaData || !width || !height) return 255;
    var cw = Math.max(2, Math.floor(width * 0.15));
    var ch = Math.max(2, Math.floor(height * 0.15));
    var sum = 0;
    var count = 0;

    function sampleRegion(x0, x1, y0, y1) {
      for (var y = y0; y < y1; y++) {
        for (var x = x0; x < x1; x++) {
          var idx = (y * width + x) * 4;
          var r = rgbaData[idx];
          var g = rgbaData[idx + 1];
          var b = rgbaData[idx + 2];
          sum += 0.299 * r + 0.587 * g + 0.114 * b;
          count++;
        }
      }
    }

    sampleRegion(0, cw, 0, ch);
    sampleRegion(width - cw, width, 0, ch);
    return count > 0 ? Math.round(sum / count) : 255;
  }

  function hexToRgb(hex) {
    var clean = String(hex || "#ffffff").replace("#", "");
    if (clean.length !== 6) return [255, 255, 255];
    return [
      parseInt(clean.slice(0, 2), 16),
      parseInt(clean.slice(2, 4), 16),
      parseInt(clean.slice(4, 6), 16)
    ];
  }

  function applySmartBackground(canvas, targetHex, tolerance) {
    if (!canvas || !targetHex || targetHex === "none") return canvas;
    var w = canvas.width;
    var h = canvas.height;
    var ctx = canvas.getContext("2d");
    var imgData = ctx.getImageData(0, 0, w, h);
    var d = imgData.data;
    var tol = Number(tolerance) || 34;
    var featherMax = tol * 1.45;
    var target = hexToRgb(targetHex);

    // 1. 상단/좌/우 테두리(하단 25% 옷 영역 제외)에서 배경 기준색 샘플링
    var rs = [], gs = [], bs = [];
    var step = Math.max(1, Math.floor(Math.min(w, h) / 40));
    var sideEnd = Math.floor(h * 0.72);
    var i, x, y;
    for (x = 0; x < w; x += step) {
      i = x * 4;
      rs.push(d[i]); gs.push(d[i + 1]); bs.push(d[i + 2]);
    }
    for (y = 0; y < sideEnd; y += step) {
      i = (y * w) * 4;
      rs.push(d[i]); gs.push(d[i + 1]); bs.push(d[i + 2]);
      i = (y * w + (w - 1)) * 4;
      rs.push(d[i]); gs.push(d[i + 1]); bs.push(d[i + 2]);
    }
    var med = function (arr) {
      var s = arr.slice().sort(function (a, b) { return a - b; });
      return s[Math.floor(s.length / 2)] || 255;
    };
    var baseR = med(rs), baseG = med(gs), baseB = med(bs);

    function colorDist(idx) {
      var dr = d[idx] - baseR;
      var dg = d[idx + 1] - baseG;
      var db = d[idx + 2] - baseB;
      return Math.sqrt(dr * dr + dg * dg + db * db);
    }

    // 2. 좌/우/상단 테두리에서 시작하는 4-방향 BFS Flood-Fill
    var total = w * h;
    var visited = new Uint8Array(total);
    var bgMask = new Uint8Array(total);
    var queue = new Int32Array(total);
    var head = 0, tail = 0;

    function tryPush(px, py) {
      if (px < 0 || px >= w || py < 0 || py >= h) return;
      var p = py * w + px;
      if (visited[p]) return;
      visited[p] = 1;
      if (colorDist(p * 4) <= tol) {
        bgMask[p] = 1;
        queue[tail++] = p;
      }
    }

    for (x = 0; x < w; x++) tryPush(x, 0);
    for (y = 0; y < Math.floor(h * 0.85); y++) {
      tryPush(0, y);
      tryPush(w - 1, y);
    }

    while (head < tail) {
      var p = queue[head++];
      var cx = p % w;
      var cy = (p - cx) / w;
      if (cx > 0) tryPush(cx - 1, cy);
      if (cx + 1 < w) tryPush(cx + 1, cy);
      if (cy > 0) tryPush(cx, cy - 1);
      if (cy + 1 < h) tryPush(cx, cy + 1);
    }

    // 3. 배경 교체 + 경계 소프트 페더링
    for (y = 0; y < h; y++) {
      for (x = 0; x < w; x++) {
        var pos = y * w + x;
        var pIdx = pos * 4;
        if (bgMask[pos]) {
          d[pIdx] = target[0];
          d[pIdx + 1] = target[1];
          d[pIdx + 2] = target[2];
          d[pIdx + 3] = 255;
        } else {
          var touchesBg =
            (x > 0 && bgMask[pos - 1]) ||
            (x + 1 < w && bgMask[pos + 1]) ||
            (y > 0 && bgMask[pos - w]) ||
            (y + 1 < h && bgMask[pos + w]);
          if (touchesBg) {
            var dist = colorDist(pIdx);
            if (dist <= featherMax) {
              var t = 1 - (dist - tol) / Math.max(1, featherMax - tol);
              var alpha = Math.max(0, Math.min(0.85, t * 0.85));
              d[pIdx] = Math.round(d[pIdx] * (1 - alpha) + target[0] * alpha);
              d[pIdx + 1] = Math.round(d[pIdx + 1] * (1 - alpha) + target[1] * alpha);
              d[pIdx + 2] = Math.round(d[pIdx + 2] * (1 - alpha) + target[2] * alpha);
            }
          }
        }
      }
    }

    ctx.putImageData(imgData, 0, 0);
    return canvas;
  }

  function compositeAiConfidenceMask(rgbaData, confidenceArr, width, height, targetHex, softness) {
    if (!rgbaData || !confidenceArr || !width || !height || !targetHex || targetHex === "none") {
      return rgbaData;
    }
    var target = hexToRgb(targetHex);
    var total = width * height;

    // 중앙 20% 영역 vs 상단 모서리 15% 영역 평균 confidence 비교로 방향 자동 보정
    var cx0 = Math.floor(width * 0.4), cx1 = Math.max(cx0 + 1, Math.ceil(width * 0.6));
    var cy0 = Math.floor(height * 0.35), cy1 = Math.max(cy0 + 1, Math.ceil(height * 0.65));
    var cSum = 0, cCnt = 0;
    var x, y, idx;
    for (y = cy0; y < cy1; y++) {
      for (x = cx0; x < cx1; x++) {
        cSum += confidenceArr[y * width + x];
        cCnt++;
      }
    }
    var kw = Math.max(1, Math.floor(width * 0.15));
    var kh = Math.max(1, Math.floor(height * 0.15));
    var eSum = 0, eCnt = 0;
    for (y = 0; y < kh; y++) {
      for (x = 0; x < kw; x++) {
        eSum += confidenceArr[y * width + x];
        eCnt++;
      }
      for (x = width - kw; x < width; x++) {
        eSum += confidenceArr[y * width + x];
        eCnt++;
      }
    }
    var centerMean = cCnt ? (cSum / cCnt) : 1;
    var edgeMean = eCnt ? (eSum / eCnt) : 0;
    var invert = centerMean < edgeMean;

    // softness(10~80) -> 경계 전환 반폭 (0.04 ~ 0.30)
    var sVal = Number(softness);
    if (!isFinite(sVal)) sVal = 34;
    var halfBand = Math.max(0.04, Math.min(0.32, (sVal / 100) * 0.35));
    var lo = 0.5 - halfBand;
    var hi = 0.5 + halfBand;
    var span = Math.max(0.01, hi - lo);

    var out = new Uint8ClampedArray(rgbaData);
    for (var p = 0; p < total; p++) {
      var conf = confidenceArr[p];
      if (invert) conf = 1 - conf;
      var alpha;
      if (conf <= lo) alpha = 0;
      else if (conf >= hi) alpha = 1;
      else alpha = (conf - lo) / span;

      if (alpha < 1) {
        idx = p * 4;
        out[idx] = Math.round(out[idx] * alpha + target[0] * (1 - alpha));
        out[idx + 1] = Math.round(out[idx + 1] * alpha + target[1] * (1 - alpha));
        out[idx + 2] = Math.round(out[idx + 2] * alpha + target[2] * (1 - alpha));
        out[idx + 3] = 255;
      }
    }
    return out;
  }

  var Core = {
    PRESETS: PRESETS,
    cmToPx300: cmToPx300,
    computePrintSheetLayout: computePrintSheetLayout,
    patchJpegDpiBytes: patchJpegDpiBytes,
    analyzeBackgroundLuma: analyzeBackgroundLuma,
    applySmartBackground: applySmartBackground,
    compositeAiConfidenceMask: compositeAiConfidenceMask
  };

  if (typeof module !== "undefined" && module.exports) {
    module.exports = Core;
  }
  root.PassportPhotoCore = Core;

  if (typeof document === "undefined") return;

  var $ = function (s) { return document.querySelector(s); };
  var $$ = function (s) { return Array.from(document.querySelectorAll(s)); };

  var el = {
    dropzone: $("#cropDropzone"),
    fileInput: $("#cropFileInput"),
    cameraInput: $("#cropCameraInput"),
    btnAlbumOpen: $("#btnAlbumOpen"),
    btnCameraOpen: $("#btnCameraOpen"),
    retouchDetails: $("#retouchDetails"),
    btnZoomOut: $("#btnZoomOut"),
    btnZoomIn: $("#btnZoomIn"),
    btnCenterBox: $("#btnCenterBox"),
    presetGroup: $("#presetGroup"),
    customBox: $("#customPresetBox"),
    customUnit: $("#customUnit"),
    cropW: $("#cropW"),
    cropH: $("#cropH"),
    customPxHint: $("#customPxHint"),
    btnRotLeft: $("#btnRotLeft"),
    btnRotRight: $("#btnRotRight"),
    btnFlipH: $("#btnFlipH"),
    tiltRange: $("#tiltRange"),
    tiltVal: $("#tiltVal"),
    brightRange: $("#brightRange"),
    brightVal: $("#brightVal"),
    contrastRange: $("#contrastRange"),
    contrastVal: $("#contrastVal"),
    satRange: $("#satRange"),
    satVal: $("#satVal"),
    btnAutoTone: $("#btnAutoTone"),
    btnResetTone: $("#btnResetTone"),
    bgEngineGroup: $("#bgEngineGroup"),
    aiBgStatus: $("#aiBgStatus"),
    bgModeGroup: $("#bgModeGroup"),
    bgTolerance: $("#bgTolerance"),
    bgToleranceVal: $("#bgToleranceVal"),
    bgToleranceWrap: $("#bgToleranceWrap"),
    stage: $("#cropStage"),
    wrap: $("#cropCanvasWrap"),
    canvas: $("#cropCanvas"),
    guide: $("#cropGuide"),
    toggleBioGuide: $("#toggleBioGuide"),
    cropZoom: $("#cropZoom"),
    cropZoomVal: $("#cropZoomVal"),
    previewCanvas: $("#previewCanvas"),
    previewMeta: $("#previewMeta"),
    diagList: $("#diagList"),
    targetKbSelect: $("#targetKbSelect"),
    customTargetKbWrap: $("#customTargetKbWrap"),
    customTargetKb: $("#customTargetKb"),
    qualityWrap: $("#qualityWrap"),
    quality: $("#cropQuality"),
    qualityValue: $("#cropQualityValue"),
    formatGroup: $("#cropFormatGroup"),
    downloadBtn: $("#cropDownloadBtn"),
    sheetDownloadBtn: $("#sheetDownloadBtn"),
    sheetPrintBtn: $("#sheetPrintBtn"),
    sheetPreviewWrap: $("#sheetPreviewWrap"),
    sheetPreviewCanvas: $("#sheetPreviewCanvas"),
    sheetBadge: $("#sheetBadge"),
    hint: $("#cropHint")
  };

  var state = {
    img: null,
    srcCanvas: null,
    fileName: "photo",
    preset: "passport",
    targetW: 413,
    targetH: 531,
    quality: 88,
    format: "jpeg",
    targetKbMode: "500",
    customTargetKb: 300,
    rot90: 0,
    flipH: false,
    tilt: 0,
    brightness: 0,
    contrast: 0,
    saturation: 0,
    bgEngine: "fast",
    bgColor: "none",
    bgTolerance: 34,
    aiSegmenter: null,
    aiLoading: null,
    aiMaskCache: null,
    showBioGuide: true,
    box: { x: 0, y: 0, w: 0, h: 0 },
    scale: 1,
    drag: null,
    lastBlobSize: 0,
    lastLayout: null,
    lastPhotoCanvas: null,
    lastSheetCanvas: null,
    previewTimer: null
  };

  function fmtBytes(b) {
    if (b < 1024) return b + " B";
    if (b < 1048576) return (b / 1024).toFixed(1) + " KB";
    return (b / 1048576).toFixed(2) + " MB";
  }

  function mimeFor(fmt) {
    return ({ jpeg: "image/jpeg", png: "image/png", webp: "image/webp" })[fmt] || "image/jpeg";
  }

  function setHint(msg, color) {
    if (!el.hint) return;
    el.hint.textContent = msg;
    el.hint.style.color = color || "";
  }

  function handleFile(file) {
    if (!file || (!/^image\//.test(file.type) && !/\.heic|\.heif$/i.test(file.name))) {
      setHint("⚠️ 이미지 파일(JPG, PNG, WEBP, HEIC 등)만 올릴 수 있어요.", "var(--c-err)");
      return;
    }
    setHint("🔒 사진은 서버에 전송되지 않고 브라우저에서만 처리돼요.", "");
    state.fileName = file.name.replace(/\.[^.]+$/, "") || "photo";

    var isHeic = /heic|heif/i.test(file.type) || /\.heic|\.heif/i.test(file.name);
    if (isHeic && window.heic2any) {
      setHint("⏳ HEIC 사진을 변환하는 중...", "");
      window.heic2any({ blob: file, toType: "image/png" })
        .then(function (b) { loadImg(URL.createObjectURL(b)); })
        .catch(function () { setHint("⚠️ HEIC 변환에 실패했어요. JPG로 저장 후 올려주세요.", "var(--c-err)"); });
      return;
    }
    if (isHeic) {
      setHint("⏳ HEIC 디코더를 불러오는 중...", "");
      var s = document.createElement("script");
      s.src = "../js/libs/heic2any.min.js";
      s.onload = function () {
        window.heic2any({ blob: file, toType: "image/png" })
          .then(function (b) { loadImg(URL.createObjectURL(b)); })
          .catch(function () { setHint("⚠️ HEIC 변환에 실패했어요.", "var(--c-err)"); });
      };
      s.onerror = function () { setHint("⚠️ HEIC 디코더 로드 실패. JPG/PNG로 올려주세요.", "var(--c-err)"); };
      document.head.appendChild(s);
      return;
    }
    loadImg(URL.createObjectURL(file));
  }

  function loadImg(url) {
    var img = new Image();
    img.onload = function () {
      state.img = img;
      state.rot90 = 0;
      state.flipH = false;
      state.tilt = 0;
      if (el.tiltRange) el.tiltRange.value = "0";
      if (el.tiltVal) el.tiltVal.textContent = "0°";
      rebuildSourceCanvas();
      renderStage(true);
      if (el.downloadBtn) el.downloadBtn.disabled = false;
      if (el.sheetDownloadBtn) el.sheetDownloadBtn.disabled = false;
      if (el.sheetPrintBtn) el.sheetPrintBtn.disabled = false;
      schedulePreview();
      if (root.innerWidth <= 960 && el.stage) {
        setTimeout(function () { el.stage.scrollIntoView({ behavior: "smooth", block: "center" }); }, 120);
      }
    };
    img.onerror = function () {
      setHint("⚠️ 이 사진은 열 수 없어요. 다른 파일을 올려주세요.", "var(--c-err)");
    };
    img.src = url;
  }

  function rebuildSourceCanvas() {
    if (!state.img) return null;
    var img = state.img;
    var nw = img.naturalWidth;
    var nh = img.naturalHeight;

    // 과도하게 큰 원본은 최대 2000px로 안전 리샘플 (화질 유지 + 초고속)
    var maxSide = 2000;
    var k = Math.min(1, maxSide / Math.max(nw, nh));
    var w = Math.max(1, Math.round(nw * k));
    var h = Math.max(1, Math.round(nh * k));

    var rotSwap = (Math.abs(state.rot90) % 180) === 90;
    var cw = rotSwap ? h : w;
    var ch = rotSwap ? w : h;

    var src = document.createElement("canvas");
    src.width = cw;
    src.height = ch;
    var ctx = src.getContext("2d");
    ctx.fillStyle = "#ffffff";
    ctx.fillRect(0, 0, cw, ch);
    ctx.imageSmoothingEnabled = true;
    ctx.imageSmoothingQuality = "high";

    var bVal = 100 + state.brightness;
    var cVal = 100 + state.contrast;
    var sVal = 100 + state.saturation;
    try {
      ctx.filter = "brightness(" + bVal + "%) contrast(" + cVal + "%) saturate(" + sVal + "%)";
    } catch (e) {}

    ctx.translate(cw / 2, ch / 2);
    if (state.flipH) ctx.scale(-1, 1);
    ctx.rotate(((state.rot90 + state.tilt) * Math.PI) / 180);
    ctx.drawImage(img, -w / 2, -h / 2, w, h);

    state.srcCanvas = src;
    return src;
  }

  function renderBioOverlay() {
    if (!el.guide) return;
    var p = PRESETS[state.preset] || PRESETS.passport;
    var dirs = ["n", "s", "e", "w", "ne", "nw", "se", "sw"];
    var handlesHtml = dirs.map(function (d) {
      return '<span class="handle" data-h="' + d + '" style="position:absolute;width:15px;height:15px;background:#fff;border:2.5px solid var(--c-primary);border-radius:50%;' + handlePos(d) + 'z-index:3;"></span>';
    }).join("");

    var svgHtml = "";
    if (state.showBioGuide) {
      el.guide.classList.add("crop-guide--bio");
      var topY = Math.round(p.headTop * 100);
      var chinY = Math.round(p.chinBot * 100);
      var eyeY = Math.round(p.eyeLine * 100);
      var cy = (topY + chinY) / 2;
      var ry = (chinY - topY) / 2;
      var rx = Math.max(16, Math.min(28, ry * 0.62 * (state.targetH / state.targetW)));
      svgHtml =
        '<svg class="bio-overlay" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">' +
          '<line x1="50" y1="0" x2="50" y2="100" stroke="rgba(255,255,255,0.55)" stroke-width="0.6" stroke-dasharray="2 2"/>' +
          '<line x1="0" y1="' + topY + '" x2="100" y2="' + topY + '" stroke="rgba(59,130,246,0.9)" stroke-width="0.7" stroke-dasharray="3 2"/>' +
          '<line x1="0" y1="' + chinY + '" x2="100" y2="' + chinY + '" stroke="rgba(59,130,246,0.9)" stroke-width="0.7" stroke-dasharray="3 2"/>' +
          '<line x1="0" y1="' + eyeY + '" x2="100" y2="' + eyeY + '" stroke="rgba(16,185,129,0.9)" stroke-width="0.7" stroke-dasharray="2 2"/>' +
          '<ellipse cx="50" cy="' + cy + '" rx="' + rx.toFixed(1) + '" ry="' + ry.toFixed(1) + '" fill="rgba(255,255,255,0.06)" stroke="rgba(255,255,255,0.88)" stroke-width="0.9"/>' +
          '<path d="M 10 100 Q 50 ' + (chinY + 8) + ' 90 100" fill="none" stroke="rgba(255,255,255,0.5)" stroke-width="0.7" stroke-dasharray="2 2"/>' +
        '</svg>' +
        '<span class="bio-tag bio-tag--top">정수리</span>' +
        '<span class="bio-tag bio-tag--eye" style="top:' + eyeY + '%">눈높이</span>' +
        '<span class="bio-tag bio-tag--chin" style="top:' + chinY + '%">턱선</span>';
    } else {
      el.guide.classList.remove("crop-guide--bio");
    }

    el.guide.innerHTML = svgHtml + handlesHtml;
  }

  function handlePos(d) {
    var p = {
      n: "left:50%;top:-7px;transform:translateX(-50%);cursor:ns-resize;",
      s: "left:50%;bottom:-7px;transform:translateX(-50%);cursor:ns-resize;",
      e: "right:-7px;top:50%;transform:translateY(-50%);cursor:ew-resize;",
      w: "left:-7px;top:50%;transform:translateY(-50%);cursor:ew-resize;",
      ne: "right:-7px;top:-7px;cursor:nesw-resize;",
      nw: "left:-7px;top:-7px;cursor:nwse-resize;",
      se: "right:-7px;bottom:-7px;cursor:nwse-resize;",
      sw: "left:-7px;bottom:-7px;cursor:nesw-resize;"
    };
    return p[d] || "";
  }

  function renderStage(resetBox) {
    if (!state.srcCanvas || !el.stage || !el.canvas) return;
    var src = state.srcCanvas;
    var maxW = Math.max(200, el.stage.clientWidth - 28);
    var maxH = 440;

    var fit = Math.min(maxW / src.width, maxH / src.height, 1);
    var dispW = Math.max(1, Math.round(src.width * fit));
    var dispH = Math.max(1, Math.round(src.height * fit));
    var prevScale = state.scale || 1;
    state.scale = src.width / dispW;

    el.canvas.width = dispW;
    el.canvas.height = dispH;
    var ctx = el.canvas.getContext("2d");
    ctx.clearRect(0, 0, dispW, dispH);
    ctx.drawImage(src, 0, 0, dispW, dispH);

    el.stage.querySelectorAll(".crop-empty").forEach(function (n) { n.remove(); });
    if (el.wrap) el.wrap.classList.remove("hidden");

    var ratio = state.targetW / state.targetH;
    if (resetBox || !state.box.w) {
      var bw = dispW * 0.72;
      var bh = bw / ratio;
      if (bh > dispH * 0.90) {
        bh = dispH * 0.90;
        bw = bh * ratio;
      }
      state.box = { x: (dispW - bw) / 2, y: (dispH - bh) / 2, w: bw, h: bh };
      if (el.cropZoom) { el.cropZoom.value = "100"; }
      if (el.cropZoomVal) { el.cropZoomVal.textContent = "100%"; }
    } else {
      // 비율 유지 및 스케일 보정
      var scaleRatio = prevScale / state.scale;
      var cx = (state.box.x + state.box.w / 2) * scaleRatio;
      var cy = (state.box.y + state.box.h / 2) * scaleRatio;
      var nw = Math.min(dispW, Math.max(24, state.box.w * scaleRatio));
      var nh = nw / ratio;
      if (nh > dispH) { nh = dispH; nw = nh * ratio; }
      state.box = {
        x: Math.max(0, Math.min(cx - nw / 2, dispW - nw)),
        y: Math.max(0, Math.min(cy - nh / 2, dispH - nh)),
        w: nw,
        h: nh
      };
    }

    renderBioOverlay();
    positionGuide();
  }

  function positionGuide() {
    if (!el.guide) return;
    var b = state.box;
    el.guide.style.left = b.x + "px";
    el.guide.style.top = b.y + "px";
    el.guide.style.width = b.w + "px";
    el.guide.style.height = b.h + "px";
  }

  function setAiStatus(msg, color) {
    if (!el.aiBgStatus) return;
    el.aiBgStatus.textContent = msg || "";
    el.aiBgStatus.style.color = color || "";
  }

  function ensureAiSegmenter() {
    if (state.aiSegmenter) return Promise.resolve(state.aiSegmenter);
    if (state.aiLoading) return state.aiLoading;
    setAiStatus("⏳ AI 인물 분리 모델 로딩 중 (약 250KB · 최초 1회만)...", "var(--c-primary-dark)");

    state.aiLoading = import("https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@0.10.14/vision_bundle.mjs")
      .then(function (mod) {
        return mod.FilesetResolver.forVisionTasks("https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@0.10.14/wasm")
          .then(function (vision) {
            var modelUrl = "https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_segmenter/float16/latest/selfie_segmenter.tflite";
            return mod.ImageSegmenter.createFromOptions(vision, {
              baseOptions: { modelAssetPath: modelUrl, delegate: "GPU" },
              runningMode: "IMAGE",
              outputCategoryMask: false,
              outputConfidenceMasks: true
            }).catch(function () {
              return mod.ImageSegmenter.createFromOptions(vision, {
                baseOptions: { modelAssetPath: modelUrl, delegate: "CPU" },
                runningMode: "IMAGE",
                outputCategoryMask: false,
                outputConfidenceMasks: true
              });
            });
          });
      })
      .then(function (seg) {
        state.aiSegmenter = seg;
        state.aiLoading = null;
        setAiStatus("✅ 브라우저 AI 인물 분리 준비 완료 (서버 전송 없음)", "var(--c-ok)");
        return seg;
      })
      .catch(function () {
        state.aiLoading = null;
        state.bgEngine = "fast";
        $$("#bgEngineGroup .seg__btn").forEach(function (x) {
          x.classList.toggle("active", x.dataset.bge === "fast");
        });
        setAiStatus("⚠️ AI 모델 로드에 실패해 빠른 벽면 정리 모드로 전환했어요.", "var(--c-err)");
        return null;
      });
    return state.aiLoading;
  }

  function buildCroppedCanvasBase() {
    if (!state.srcCanvas) return null;
    var src = state.srcCanvas;
    var sc = state.scale;
    var sx = state.box.x * sc;
    var sy = state.box.y * sc;
    var sw = Math.max(1, state.box.w * sc);
    var sh = Math.max(1, state.box.h * sc);

    var out = document.createElement("canvas");
    out.width = state.targetW;
    out.height = state.targetH;
    var ctx = out.getContext("2d");
    ctx.fillStyle = "#ffffff";
    ctx.fillRect(0, 0, out.width, out.height);
    ctx.imageSmoothingEnabled = true;
    ctx.imageSmoothingQuality = "high";
    ctx.drawImage(src, sx, sy, sw, sh, 0, 0, state.targetW, state.targetH);

    var key = [
      state.targetW, state.targetH,
      Math.round(sx), Math.round(sy), Math.round(sw), Math.round(sh),
      state.rot90, state.tilt, state.flipH ? 1 : 0,
      state.brightness, state.contrast, state.saturation
    ].join(",");

    return { canvas: out, srcW: Math.round(sw), srcH: Math.round(sh), key: key };
  }

  async function buildCroppedCanvasAsync() {
    var base = buildCroppedCanvasBase();
    if (!base) return null;
    if (!state.bgColor || state.bgColor === "none") return base;

    if (state.bgEngine === "ai") {
      var seg = await ensureAiSegmenter();
      if (seg) {
        try {
          var confArr = null;
          if (state.aiMaskCache && state.aiMaskCache.key === base.key) {
            confArr = state.aiMaskCache.data;
          } else {
            var segRes = seg.segment(base.canvas);
            if (segRes && segRes.confidenceMasks && segRes.confidenceMasks.length > 0) {
              var mask = segRes.confidenceMasks[0];
              confArr = new Float32Array(mask.getAsFloat32Array());
              state.aiMaskCache = { key: base.key, data: confArr };
            }
            if (segRes && typeof segRes.close === "function") segRes.close();
          }
          if (confArr && confArr.length === base.canvas.width * base.canvas.height) {
            var ctx = base.canvas.getContext("2d");
            var imgData = ctx.getImageData(0, 0, base.canvas.width, base.canvas.height);
            var composited = compositeAiConfidenceMask(imgData.data, confArr, base.canvas.width, base.canvas.height, state.bgColor, state.bgTolerance);
            imgData.data.set(composited);
            ctx.putImageData(imgData, 0, 0);
            return base;
          }
        } catch (e) {
          setAiStatus("⚠️ AI 추론 오류로 빠른 벽면 정리로 대체했어요.", "var(--c-err)");
        }
      }
    }

    applySmartBackground(base.canvas, state.bgColor, state.bgTolerance);
    return base;
  }

  function buildPrintSheetCanvas(photoCanvas) {
    var layout = computePrintSheetLayout(photoCanvas.width, photoCanvas.height, 1800, 1200, 24, 36);
    var sheet = document.createElement("canvas");
    sheet.width = layout.sheetW;
    sheet.height = layout.sheetH;
    var ctx = sheet.getContext("2d");
    ctx.fillStyle = "#ffffff";
    ctx.fillRect(0, 0, sheet.width, sheet.height);

    for (var r = 0; r < layout.rows; r++) {
      for (var c = 0; c < layout.cols; c++) {
        var x = layout.startX + c * (layout.photoW + layout.gap);
        var y = layout.startY + r * (layout.photoH + layout.gap);
        ctx.drawImage(photoCanvas, x, y, layout.photoW, layout.photoH);

        // 얇은 절취선 가이드
        ctx.save();
        ctx.strokeStyle = "rgba(120,120,130,0.45)";
        ctx.lineWidth = 1.5;
        ctx.setLineDash([8, 6]);
        ctx.strokeRect(x + 0.5, y + 0.5, layout.photoW - 1, layout.photoH - 1);
        ctx.restore();
      }
    }
    return { canvas: sheet, layout: layout };
  }

  function canvasToBlob(canvas, fmt, qualityVal) {
    return new Promise(function (resolve, reject) {
      canvas.toBlob(
        function (b) { b ? resolve(b) : reject(new Error("toBlob failed")); },
        mimeFor(fmt),
        fmt === "png" ? undefined : qualityVal
      );
    });
  }

  async function patchIfJpeg(blob) {
    if (state.format !== "jpeg") return blob;
    try {
      var ab = await blob.arrayBuffer();
      var patched = patchJpegDpiBytes(new Uint8Array(ab), 300);
      return new Blob([patched], { type: "image/jpeg" });
    } catch (e) {
      return blob;
    }
  }

  function getActiveTargetKB() {
    if (state.targetKbMode === "manual") return 0;
    if (state.targetKbMode === "custom") return Math.max(20, parseInt(el.customTargetKb && el.customTargetKb.value, 10) || 300);
    return parseInt(state.targetKbMode, 10) || 0;
  }

  async function encodeCanvas(canvas, overrideFormat) {
    var fmt = overrideFormat || state.format;
    var targetKB = overrideFormat ? 0 : getActiveTargetKB();

    if (fmt === "png" || targetKB <= 0) {
      var q = overrideFormat ? 0.94 : (state.quality / 100);
      var rawBlob = await canvasToBlob(canvas, fmt, q);
      if (fmt === "jpeg") {
        var ab = await rawBlob.arrayBuffer();
        return { blob: new Blob([patchJpegDpiBytes(new Uint8Array(ab), 300)], { type: "image/jpeg" }), qualityUsed: Math.round(q * 100) };
      }
      return { blob: rawBlob, qualityUsed: Math.round(q * 100) };
    }

    var targetBytes = targetKB * 1024;
    var lo = 0.15, hi = 0.98, bestBlob = null, bestQ = 0.85;
    for (var i = 0; i < 7; i++) {
      var mid = (lo + hi) / 2;
      var testBlob = await canvasToBlob(canvas, fmt, mid);
      if (testBlob.size <= targetBytes) {
        bestBlob = testBlob;
        bestQ = mid;
        lo = mid;
      } else {
        hi = mid;
      }
    }
    if (!bestBlob) {
      bestBlob = await canvasToBlob(canvas, fmt, 0.15);
      bestQ = 0.15;
    }
    var finalBlob = await patchIfJpeg(bestBlob);
    return { blob: finalBlob, qualityUsed: Math.round(bestQ * 100) };
  }

  function schedulePreview() {
    if (!state.srcCanvas) return;
    clearTimeout(state.previewTimer);
    state.previewTimer = setTimeout(updateLivePreview, 120);
  }

  async function updateLivePreview() {
    if (!state.srcCanvas) return;
    var res = await buildCroppedCanvasAsync();
    if (!res) return;
    state.lastPhotoCanvas = res.canvas;

    // 1. 단일 결과 미리보기 캔버스
    if (el.previewCanvas) {
      el.previewCanvas.width = res.canvas.width;
      el.previewCanvas.height = res.canvas.height;
      var pCtx = el.previewCanvas.getContext("2d");
      pCtx.clearRect(0, 0, res.canvas.width, res.canvas.height);
      pCtx.drawImage(res.canvas, 0, 0);
    }

    // 2. 인코딩 예상 용량 & 자가진단
    var encoded = await encodeCanvas(res.canvas);
    state.lastBlobSize = encoded.blob.size;
    var kb = encoded.blob.size / 1024;
    var p = PRESETS[state.preset] || PRESETS.passport;

    if (el.previewMeta) {
      el.previewMeta.textContent = state.targetW + "×" + state.targetH + "px · 300 DPI · 약 " + fmtBytes(encoded.blob.size) + " (품질 " + encoded.qualityUsed + "%)";
    }

    // 배경 휘도 검사
    var imgData = res.canvas.getContext("2d").getImageData(0, 0, res.canvas.width, res.canvas.height);
    var bgLuma = analyzeBackgroundLuma(imgData.data, res.canvas.width, res.canvas.height);

    if (el.diagList) {
      var resOk = res.srcW >= state.targetW * 0.85 && res.srcH >= state.targetH * 0.85;
      var lumaState = bgLuma >= 232 ? "ok" : (bgLuma >= 195 ? "warn" : "err");
      var lumaMsg = bgLuma >= 232 ? "배경 밝기 양호 (" + bgLuma + "/255)" :
                    (bgLuma >= 195 ? "배경 약간 어두움 (" + bgLuma + "/255 · 흰색 보정 권장)" :
                    "배경 어두움/색상 있음 (" + bgLuma + "/255 · 순백색 정리 추천)");
      var sizeOk = !p.maxKB || kb <= p.maxKB;
      var items = [
        { cls: resOk ? "ok" : "warn", text: resOk ? "✅ 해상도 충분 (" + res.srcW + "×" + res.srcH + "px 원본 영역)" : "⚠️ 원본 해상도 다소 낮음 (확대 시 화질 저하 가능)" },
        { cls: lumaState, text: (lumaState === "ok" ? "✅ " : (lumaState === "warn" ? "⚠️ " : "🚨 ")) + lumaMsg },
        { cls: sizeOk ? "ok" : "warn", text: sizeOk ? "✅ 파일 용량 적합 (" + fmtBytes(encoded.blob.size) + " / 권장 " + p.maxKB + "KB 이하)" : "⚠️ 용량 초과 (" + fmtBytes(encoded.blob.size) + " → 목표 KB 자동 맞춤 추천)" },
        { cls: "ok", text: "✅ 공식 규격 · 300 DPI 헤더 적용 (" + state.targetW + "×" + state.targetH + "px)" }
      ];
      el.diagList.innerHTML = items.map(function (it) {
        return '<li class="diag-item diag-item--' + it.cls + '">' + it.text + '</li>';
      }).join("");
    }

    // 3. 4×6 인화지 자동 다중 배치판 미리보기
    var sheetRes = buildPrintSheetCanvas(res.canvas);
    state.lastSheetCanvas = sheetRes.canvas;
    state.lastLayout = sheetRes.layout;

    if (el.sheetPreviewWrap) el.sheetPreviewWrap.classList.remove("hidden");
    if (el.sheetBadge) el.sheetBadge.textContent = "4×6 인화지 1장 · " + sheetRes.layout.count + "장 자동 배치 (" + sheetRes.layout.cols + "×" + sheetRes.layout.rows + ")";
    if (el.sheetDownloadBtn) el.sheetDownloadBtn.textContent = "🖼️ 4×6 인화지(" + sheetRes.layout.count + "장) 다운로드";
    if (el.sheetPreviewCanvas) {
      el.sheetPreviewCanvas.width = sheetRes.canvas.width;
      el.sheetPreviewCanvas.height = sheetRes.canvas.height;
      el.sheetPreviewCanvas.getContext("2d").drawImage(sheetRes.canvas, 0, 0);
    }
  }

  function downloadBlob(blob, name) {
    var url = URL.createObjectURL(blob);
    var a = document.createElement("a");
    a.href = url;
    a.download = name;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(function () { URL.revokeObjectURL(url); }, 4000);
  }

  async function runSingleDownload() {
    if (!state.srcCanvas) return;
    el.downloadBtn.disabled = true;
    var origText = el.downloadBtn.textContent;
    el.downloadBtn.textContent = "⏳ 최적화 중...";
    try {
      var res = await buildCroppedCanvasAsync();
      var encoded = await encodeCanvas(res.canvas);
      var ext = state.format === "jpeg" ? "jpg" : state.format;
      downloadBlob(encoded.blob, state.fileName + "-" + state.preset + "-" + state.targetW + "x" + state.targetH + "." + ext);
      setHint("✅ 저장 완료! " + state.targetW + "×" + state.targetH + "px · 300 DPI · " + fmtBytes(encoded.blob.size), "var(--c-ok)");
    } catch (e) {
      setHint("⚠️ 저장에 실패했어요. 다시 시도해 주세요.", "var(--c-err)");
    } finally {
      el.downloadBtn.disabled = false;
      el.downloadBtn.textContent = origText;
    }
  }

  async function runSheetDownload() {
    if (!state.srcCanvas) return;
    el.sheetDownloadBtn.disabled = true;
    var origText = el.sheetDownloadBtn.textContent;
    el.sheetDownloadBtn.textContent = "⏳ 인화지 생성 중...";
    try {
      var res = await buildCroppedCanvasAsync();
      var sheetRes = buildPrintSheetCanvas(res.canvas);
      var encoded = await encodeCanvas(sheetRes.canvas, "jpeg");
      downloadBlob(encoded.blob, state.fileName + "-" + state.preset + "-4x6-" + sheetRes.layout.count + "pcs.jpg");
      setHint("✅ 4×6 인화지(" + sheetRes.layout.count + "장) 저장 완료! 편의점·다이소·사진관에서 '4×6 무여백 인화'로 출력하세요.", "var(--c-ok)");
    } catch (e) {
      setHint("⚠️ 인화지 생성에 실패했어요.", "var(--c-err)");
    } finally {
      el.sheetDownloadBtn.disabled = false;
      el.sheetDownloadBtn.textContent = origText;
    }
  }

  function runSheetPrint() {
    if (!state.lastSheetCanvas) return;
    var dataUrl = state.lastSheetCanvas.toDataURL("image/jpeg", 0.95);
    var isLandscape = state.lastLayout && state.lastLayout.orientation === "landscape";
    var w = window.open("", "_blank", "width=820,height=640");
    if (!w) {
      setHint("⚠️ 팝업 차단을 해제한 뒤 인쇄 버튼을 눌러주세요.", "var(--c-err)");
      return;
    }
    w.document.write(
      '<!DOCTYPE html><html lang="ko"><head><meta charset="UTF-8"><title>4×6 인화지 출력</title>' +
      '<style>@page{size:' + (isLandscape ? '6in 4in' : '4in 6in') + ';margin:0}body{margin:0;display:flex;align-items:center;justify-content:center;background:#fff}img{width:100%;height:auto;max-width:' + (isLandscape ? '6in' : '4in') + ';display:block}</style>' +
      '</head><body><img src="' + dataUrl + '" onload="window.print()" /></body></html>'
    );
    w.document.close();
  }

  function autoTone() {
    if (!state.img) return;
    var sample = document.createElement("canvas");
    sample.width = 96;
    sample.height = 96;
    var sCtx = sample.getContext("2d");
    sCtx.drawImage(state.img, 0, 0, 96, 96);
    var d = sCtx.getImageData(0, 0, 96, 96).data;
    var sum = 0;
    for (var i = 0; i < d.length; i += 4) {
      sum += 0.299 * d[i] + 0.587 * d[i + 1] + 0.114 * d[i + 2];
    }
    var avg = sum / (d.length / 4);
    var bBoost = Math.max(-15, Math.min(24, Math.round((158 - avg) * 0.35)));
    state.brightness = bBoost;
    state.contrast = 8;
    if (el.brightRange) el.brightRange.value = String(state.brightness);
    if (el.brightVal) el.brightVal.textContent = (state.brightness > 0 ? "+" : "") + state.brightness;
    if (el.contrastRange) el.contrastRange.value = String(state.contrast);
    if (el.contrastVal) el.contrastVal.textContent = "+" + state.contrast;
    rebuildSourceCanvas();
    renderStage(false);
    schedulePreview();
  }

  function resetTone() {
    state.rot90 = 0;
    state.flipH = false;
    state.tilt = 0;
    state.brightness = 0;
    state.contrast = 0;
    state.saturation = 0;
    if (el.tiltRange) el.tiltRange.value = "0";
    if (el.tiltVal) el.tiltVal.textContent = "0°";
    if (el.brightRange) el.brightRange.value = "0";
    if (el.brightVal) el.brightVal.textContent = "0";
    if (el.contrastRange) el.contrastRange.value = "0";
    if (el.contrastVal) el.contrastVal.textContent = "0";
    if (el.satRange) el.satRange.value = "0";
    if (el.satVal) el.satVal.textContent = "0";
    if (state.img) {
      rebuildSourceCanvas();
      renderStage(true);
      schedulePreview();
    }
  }

  function updateCustomSize() {
    var unit = el.customUnit ? el.customUnit.value : "px";
    var wRaw = parseFloat(el.cropW && el.cropW.value) || 413;
    var hRaw = parseFloat(el.cropH && el.cropH.value) || 531;
    if (unit === "cm") {
      state.targetW = cmToPx300(wRaw);
      state.targetH = cmToPx300(hRaw);
      if (el.customPxHint) el.customPxHint.textContent = "→ 300 DPI 환산: " + state.targetW + " × " + state.targetH + " px";
    } else {
      state.targetW = Math.max(16, Math.round(wRaw));
      state.targetH = Math.max(16, Math.round(hRaw));
      if (el.customPxHint) el.customPxHint.textContent = "→ 약 " + (state.targetW / 300 * 2.54).toFixed(1) + " × " + (state.targetH / 300 * 2.54).toFixed(1) + " cm (300 DPI)";
    }
    if (state.srcCanvas) {
      renderStage(true);
      schedulePreview();
    }
  }

  function setPreset(btn) {
    state.preset = btn.dataset.preset;
    var p = PRESETS[state.preset] || PRESETS.passport;
    $$("#presetGroup .preset").forEach(function (b) { b.classList.toggle("active", b === btn); });

    if (state.preset === "custom") {
      if (el.customBox) el.customBox.classList.remove("hidden");
      updateCustomSize();
    } else {
      if (el.customBox) el.customBox.classList.add("hidden");
      state.targetW = p.w;
      state.targetH = p.h;
      // 프리셋 권장 용량 자동 제안
      if (el.targetKbSelect && (p.maxKB === 500 || p.maxKB === 240 || p.maxKB === 200)) {
        state.targetKbMode = String(p.maxKB);
        el.targetKbSelect.value = state.targetKbMode;
        if (el.customTargetKbWrap) el.customTargetKbWrap.classList.add("hidden");
        if (el.qualityWrap) el.qualityWrap.classList.add("hidden");
      }
      if (state.srcCanvas) {
        renderStage(true);
        schedulePreview();
      }
    }
  }

  function bindDrag() {
    if (!el.guide) return;
    el.guide.addEventListener("pointerdown", function (e) {
      if (!state.srcCanvas) return;
      e.preventDefault();
      var mode = e.target.classList.contains("handle") ? e.target.dataset.h : "move";
      state.drag = { mode: mode, sx: e.clientX, sy: e.clientY, orig: Object.assign({}, state.box) };
      el.guide.setPointerCapture(e.pointerId);
    });

    el.guide.addEventListener("pointermove", function (e) {
      if (!state.drag || !state.srcCanvas) return;
      var dx = e.clientX - state.drag.sx;
      var dy = e.clientY - state.drag.sy;
      var o = state.drag.orig;
      var x = o.x, y = o.y, w = o.w, h = o.h;
      var ratio = state.targetW / state.targetH;
      var minW = 28;
      var m = state.drag.mode;

      if (m === "move") {
        x = o.x + dx;
        y = o.y + dy;
      } else {
        if (m.indexOf("e") !== -1) w = o.w + dx;
        if (m.indexOf("s") !== -1) h = o.h + dy;
        if (m.indexOf("w") !== -1) { w = o.w - dx; x = o.x + dx; }
        if (m.indexOf("n") !== -1) { h = o.h - dy; y = o.y + dy; }
        var newW = (m === "n" || m === "s") ? Math.max(minW, h * ratio) : Math.max(minW, w);
        var newH = newW / ratio;
        if (m.indexOf("w") !== -1) x = o.x + (o.w - newW);
        if (m.indexOf("n") !== -1) y = o.y + (o.h - newH);
        w = newW;
        h = newH;
      }

      var cw = el.canvas.width;
      var ch = el.canvas.height;
      if (w > cw) { w = cw; h = w / ratio; }
      if (h > ch) { h = ch; w = h * ratio; }
      x = Math.max(0, Math.min(x, cw - w));
      y = Math.max(0, Math.min(y, ch - h));

      state.box = { x: x, y: y, w: w, h: h };
      positionGuide();
      schedulePreview();
    });

    var end = function () { state.drag = null; };
    el.guide.addEventListener("pointerup", end);
    el.guide.addEventListener("pointercancel", end);
  }

  function bind() {
    if (el.dropzone && el.fileInput) {
      el.dropzone.addEventListener("click", function () { el.fileInput.click(); });
      el.dropzone.addEventListener("keydown", function (e) {
        if (e.key === "Enter" || e.key === " ") { e.preventDefault(); el.fileInput.click(); }
      });
      ["dragenter", "dragover"].forEach(function (ev) {
        el.dropzone.addEventListener(ev, function (e) { e.preventDefault(); e.stopPropagation(); el.dropzone.classList.add("dragging"); });
      });
      ["dragleave", "drop"].forEach(function (ev) {
        el.dropzone.addEventListener(ev, function (e) { e.preventDefault(); e.stopPropagation(); el.dropzone.classList.remove("dragging"); });
      });
      el.dropzone.addEventListener("drop", function (e) {
        if (e.dataTransfer && e.dataTransfer.files[0]) handleFile(e.dataTransfer.files[0]);
      });
      el.fileInput.addEventListener("change", function (e) {
        if (e.target.files[0]) handleFile(e.target.files[0]);
        e.target.value = "";
      });
    }
    if (el.btnAlbumOpen && el.fileInput) {
      el.btnAlbumOpen.addEventListener("click", function (e) {
        e.stopPropagation();
        el.fileInput.click();
      });
    }
    if (el.btnCameraOpen && el.cameraInput) {
      el.btnCameraOpen.addEventListener("click", function (e) {
        e.stopPropagation();
        el.cameraInput.click();
      });
      el.cameraInput.addEventListener("change", function (e) {
        if (e.target.files[0]) handleFile(e.target.files[0]);
        e.target.value = "";
      });
    }

    if (el.presetGroup) {
      el.presetGroup.addEventListener("click", function (e) {
        var b = e.target.closest(".preset");
        if (b) setPreset(b);
      });
    }
    if (el.customUnit) el.customUnit.addEventListener("change", function () {
      if (el.customUnit.value === "cm") { el.cropW.value = "3.5"; el.cropH.value = "4.5"; el.cropW.step = "0.1"; el.cropH.step = "0.1"; }
      else { el.cropW.value = "413"; el.cropH.value = "531"; el.cropW.step = "1"; el.cropH.step = "1"; }
      updateCustomSize();
    });
    if (el.cropW) el.cropW.addEventListener("input", updateCustomSize);
    if (el.cropH) el.cropH.addEventListener("input", updateCustomSize);

    // 회전 / 반전 / 미세 기울기
    if (el.btnRotLeft) el.btnRotLeft.addEventListener("click", function () {
      if (!state.img) return;
      state.rot90 = (state.rot90 - 90) % 360;
      rebuildSourceCanvas();
      renderStage(true);
      schedulePreview();
    });
    if (el.btnRotRight) el.btnRotRight.addEventListener("click", function () {
      if (!state.img) return;
      state.rot90 = (state.rot90 + 90) % 360;
      rebuildSourceCanvas();
      renderStage(true);
      schedulePreview();
    });
    if (el.btnFlipH) el.btnFlipH.addEventListener("click", function () {
      if (!state.img) return;
      state.flipH = !state.flipH;
      rebuildSourceCanvas();
      renderStage(false);
      schedulePreview();
    });
    if (el.tiltRange) el.tiltRange.addEventListener("input", function () {
      state.tilt = parseFloat(el.tiltRange.value) || 0;
      if (el.tiltVal) el.tiltVal.textContent = (state.tilt > 0 ? "+" : "") + state.tilt + "°";
      if (state.img) { rebuildSourceCanvas(); renderStage(false); schedulePreview(); }
    });

    // 톤 보정
    var bindTone = function (rangeEl, valEl, key) {
      if (!rangeEl) return;
      rangeEl.addEventListener("input", function () {
        state[key] = parseInt(rangeEl.value, 10) || 0;
        if (valEl) valEl.textContent = (state[key] > 0 ? "+" : "") + state[key];
        if (state.img) { rebuildSourceCanvas(); renderStage(false); schedulePreview(); }
      });
    };
    bindTone(el.brightRange, el.brightVal, "brightness");
    bindTone(el.contrastRange, el.contrastVal, "contrast");
    bindTone(el.satRange, el.satVal, "saturation");
    if (el.btnAutoTone) el.btnAutoTone.addEventListener("click", autoTone);
    if (el.btnResetTone) el.btnResetTone.addEventListener("click", resetTone);

    // 스마트 배경 보정 엔진 (빠른 벽면 정리 / AI 정밀 누끼)
    if (el.bgEngineGroup) {
      el.bgEngineGroup.addEventListener("click", function (e) {
        var b = e.target.closest("[data-bge]");
        if (!b) return;
        state.bgEngine = b.dataset.bge;
        $$("#bgEngineGroup .seg__btn").forEach(function (x) { x.classList.toggle("active", x === b); });
        if (state.bgEngine === "ai") {
          if (state.bgColor === "none") {
            state.bgColor = "#ffffff";
            $$("#bgModeGroup .bg-chip").forEach(function (x) { x.classList.toggle("active", x.dataset.bg === "#ffffff"); });
            if (el.bgToleranceWrap) el.bgToleranceWrap.classList.remove("hidden");
          }
          ensureAiSegmenter().then(function () { schedulePreview(); });
        } else {
          setAiStatus("", "");
          schedulePreview();
        }
      });
    }
    if (el.bgModeGroup) {
      el.bgModeGroup.addEventListener("click", function (e) {
        var b = e.target.closest("[data-bg]");
        if (!b) return;
        state.bgColor = b.dataset.bg;
        $$("#bgModeGroup .bg-chip").forEach(function (x) { x.classList.toggle("active", x === b); });
        if (el.bgToleranceWrap) el.bgToleranceWrap.classList.toggle("hidden", state.bgColor === "none");
        schedulePreview();
      });
    }
    if (el.bgTolerance) el.bgTolerance.addEventListener("input", function () {
      state.bgTolerance = parseInt(el.bgTolerance.value, 10) || 34;
      if (el.bgToleranceVal) el.bgToleranceVal.textContent = String(state.bgTolerance);
      schedulePreview();
    });

    // 가이드라인 ON/OFF & 줌
    if (el.toggleBioGuide) el.toggleBioGuide.addEventListener("change", function () {
      state.showBioGuide = el.toggleBioGuide.checked;
      renderBioOverlay();
    });
    function setZoomPct(rawPct) {
      if (!state.srcCanvas) return;
      var pct = Math.max(100, Math.min(260, parseInt(rawPct, 10) || 100));
      if (el.cropZoom) el.cropZoom.value = String(pct);
      if (el.cropZoomVal) el.cropZoomVal.textContent = pct + "%";
      var ratio = state.targetW / state.targetH;
      var cw = el.canvas.width, ch = el.canvas.height;
      var maxW = Math.min(cw, ch * ratio);
      var targetBoxW = Math.max(28, Math.min(cw, maxW * (100 / pct)));
      var targetBoxH = targetBoxW / ratio;
      var cx = state.box.x + state.box.w / 2;
      var cy = state.box.y + state.box.h / 2;
      state.box = {
        x: Math.max(0, Math.min(cx - targetBoxW / 2, cw - targetBoxW)),
        y: Math.max(0, Math.min(cy - targetBoxH / 2, ch - targetBoxH)),
        w: targetBoxW,
        h: targetBoxH
      };
      positionGuide();
      schedulePreview();
    }
    if (el.cropZoom) el.cropZoom.addEventListener("input", function () { setZoomPct(el.cropZoom.value); });
    if (el.btnZoomOut) el.btnZoomOut.addEventListener("click", function () { setZoomPct((parseInt(el.cropZoom && el.cropZoom.value, 10) || 100) - 15); });
    if (el.btnZoomIn) el.btnZoomIn.addEventListener("click", function () { setZoomPct((parseInt(el.cropZoom && el.cropZoom.value, 10) || 100) + 15); });
    if (el.btnCenterBox) el.btnCenterBox.addEventListener("click", function () {
      if (!state.srcCanvas) return;
      renderStage(true);
      schedulePreview();
    });

    // 키보드 방향키 미세 이동
    document.addEventListener("keydown", function (e) {
      if (!state.srcCanvas) return;
      if (["INPUT", "SELECT", "TEXTAREA"].indexOf(e.target.tagName) !== -1) return;
      var step = e.shiftKey ? 5 : 1;
      var moved = false;
      if (e.key === "ArrowLeft") { state.box.x = Math.max(0, state.box.x - step); moved = true; }
      if (e.key === "ArrowRight") { state.box.x = Math.min(el.canvas.width - state.box.w, state.box.x + step); moved = true; }
      if (e.key === "ArrowUp") { state.box.y = Math.max(0, state.box.y - step); moved = true; }
      if (e.key === "ArrowDown") { state.box.y = Math.min(el.canvas.height - state.box.h, state.box.y + step); moved = true; }
      if (moved) {
        e.preventDefault();
        positionGuide();
        schedulePreview();
      }
    });

    // 목표 용량(KB) / 품질 / 포맷
    if (el.targetKbSelect) el.targetKbSelect.addEventListener("change", function () {
      state.targetKbMode = el.targetKbSelect.value;
      if (el.customTargetKbWrap) el.customTargetKbWrap.classList.toggle("hidden", state.targetKbMode !== "custom");
      if (el.qualityWrap) el.qualityWrap.classList.toggle("hidden", state.targetKbMode !== "manual");
      schedulePreview();
    });
    if (el.customTargetKb) el.customTargetKb.addEventListener("input", schedulePreview);
    if (el.quality) el.quality.addEventListener("input", function () {
      state.quality = parseInt(el.quality.value, 10) || 88;
      if (el.qualityValue) el.qualityValue.textContent = state.quality + "%";
      schedulePreview();
    });
    if (el.formatGroup) el.formatGroup.addEventListener("click", function (e) {
      var b = e.target.closest("[data-cfmt]");
      if (!b) return;
      state.format = b.dataset.cfmt;
      $$("#cropFormatGroup .seg__btn").forEach(function (x) { x.classList.toggle("active", x === b); });
      schedulePreview();
    });

    // 다운로드 & 인쇄
    if (el.downloadBtn) el.downloadBtn.addEventListener("click", runSingleDownload);
    if (el.sheetDownloadBtn) el.sheetDownloadBtn.addEventListener("click", runSheetDownload);
    if (el.sheetPrintBtn) el.sheetPrintBtn.addEventListener("click", runSheetPrint);

    bindDrag();

    var rTimer = null;
    window.addEventListener("resize", function () {
      if (!state.srcCanvas) return;
      clearTimeout(rTimer);
      rTimer = setTimeout(function () { renderStage(false); schedulePreview(); }, 180);
    });
  }

  function applyQueryParams() {
    try {
      if (typeof URLSearchParams !== "function" || !root.location || !root.location.search) return;
      var qs = new URLSearchParams(root.location.search);
      var qPreset = qs.get("preset");
      if (qPreset && PRESETS[qPreset]) {
        var btn = document.querySelector('#presetGroup .preset[data-preset="' + qPreset + '"]');
        if (btn) setPreset(btn);
      }
      var qBg = qs.get("bg");
      if (qBg) {
        var bgMap = {
          "ai-white": { engine: "ai", color: "#ffffff" },
          "ai-gray":  { engine: "ai", color: "#f0f2f5" },
          "ai-blue":  { engine: "ai", color: "#e8f1fa" },
          "white":    { engine: "fast", color: "#ffffff" }
        };
        var cfg = bgMap[qBg];
        if (cfg) {
          state.bgEngine = cfg.engine;
          state.bgColor = cfg.color;
          $$("#bgEngineGroup .seg__btn").forEach(function (x) { x.classList.toggle("active", x.dataset.bge === cfg.engine); });
          $$("#bgModeGroup .bg-chip").forEach(function (x) { x.classList.toggle("active", x.dataset.bg === cfg.color); });
          if (el.bgToleranceWrap) el.bgToleranceWrap.classList.remove("hidden");
          if (el.retouchDetails) el.retouchDetails.open = true;
          if (cfg.engine === "ai") setAiStatus("🤖 AI 정밀 누끼가 선택되었어요. 사진을 올리면 자동 실행됩니다 (서버 전송 0%).", "var(--c-primary-dark)");
        }
      }
    } catch (e) {}
  }

  if (((root.matchMedia && root.matchMedia("(max-width: 768px)").matches) || root.innerWidth <= 768) && el.retouchDetails) {
    el.retouchDetails.open = false;
  }

  renderBioOverlay();
  bind();
  applyQueryParams();
})(typeof window !== "undefined" ? window : globalThis);
