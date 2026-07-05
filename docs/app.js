const state = {
  cvReady: false,
  imageBitmap: null,
  baseMaskBitmap: null,
  maskBlob: null,
  cutoutBlob: null
};

const els = {
  cvStatus: document.getElementById("cvStatus"),
  runStatus: document.getElementById("runStatus"),
  runButton: document.getElementById("runButton"),
  roughness: document.getElementById("roughness"),
  roughnessValue: document.getElementById("roughnessValue"),
  simplifyFactor: document.getElementById("simplifyFactor"),
  simplifyValue: document.getElementById("simplifyValue"),
  grabCutIterations: document.getElementById("grabCutIterations"),
  iterationsValue: document.getElementById("iterationsValue"),
  outputPrefix: document.getElementById("outputPrefix"),
  sampleSelect: document.getElementById("sampleSelect"),
  imageUpload: document.getElementById("imageUpload"),
  baseMaskUpload: document.getElementById("baseMaskUpload"),
  inputCanvas: document.getElementById("inputCanvas"),
  maskCanvas: document.getElementById("maskCanvas"),
  cutoutCanvas: document.getElementById("cutoutCanvas"),
  downloadMask: document.getElementById("downloadMask"),
  downloadCutout: document.getElementById("downloadCutout")
};

function updateRunState() {
  els.runButton.disabled = !(state.cvReady && state.imageBitmap);
}

function setStatus(text, isError = false) {
  els.runStatus.textContent = text;
  els.runStatus.classList.toggle("is-error", isError);
}

function setupRangeOutputs() {
  const sync = () => {
    els.roughnessValue.value = els.roughness.value;
    els.simplifyValue.value = Number(els.simplifyFactor.value).toFixed(3);
    els.iterationsValue.value = els.grabCutIterations.value;
  };
  [els.roughness, els.simplifyFactor, els.grabCutIterations].forEach((input) => {
    input.addEventListener("input", sync);
  });
  sync();
}

function drawBitmapToCanvas(bitmap, canvas) {
  canvas.width = bitmap.width;
  canvas.height = bitmap.height;
  const ctx = canvas.getContext("2d", { willReadFrequently: true });
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  ctx.drawImage(bitmap, 0, 0);
}

function canvasToBlob(canvas) {
  return new Promise((resolve, reject) => {
    canvas.toBlob((blob) => {
      if (!blob) {
        reject(new Error("Could not encode PNG."));
        return;
      }
      resolve(blob);
    }, "image/png");
  });
}

function downloadBlob(blob, filename) {
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
}

async function fileToBitmap(file) {
  return createImageBitmap(file);
}

async function loadBitmapFromUrl(url) {
  const response = await fetch(url);
  if (!response.ok) {
    throw new Error(`Could not load sample image (${response.status}).`);
  }
  const blob = await response.blob();
  return createImageBitmap(blob);
}

function sanitizePrefix(prefix) {
  const cleaned = (prefix || "output").trim().replace(/[^a-zA-Z0-9_-]/g, "_");
  return cleaned || "output";
}

function getRandomInt(min, max) {
  return Math.floor(Math.random() * (max - min + 1)) + min;
}

function binaryMaskFromGrabcut(grabMask) {
  const rows = grabMask.rows;
  const cols = grabMask.cols;
  const result = new cv.Mat(rows, cols, cv.CV_8UC1);

  for (let i = 0; i < grabMask.data.length; i += 1) {
    const val = grabMask.data[i];
    result.data[i] = (val === cv.GC_FGD || val === cv.GC_PR_FGD) ? 255 : 0;
  }
  return result;
}

function createRoughMask(src, baseMaskMat, roughness, simplifyFactor, grabCutIterations) {
  const rows = src.rows;
  const cols = src.cols;
  let baseMask = null;
  let gcMask = null;
  let bgdModel = null;
  let fgdModel = null;
  let contour = null;
  let approx = null;
  let hierarchy = null;
  let contours = null;
  let roughMask = null;
  let polyPoints = null;
  let polyVector = null;

  try {
    if (baseMaskMat) {
      baseMask = baseMaskMat.clone();
      if (baseMask.channels() > 1) {
        if (baseMask.channels() === 4) {
          cv.cvtColor(baseMask, baseMask, cv.COLOR_RGBA2GRAY);
        } else {
          cv.cvtColor(baseMask, baseMask, cv.COLOR_RGB2GRAY);
        }
      }
      cv.threshold(baseMask, baseMask, 127, 255, cv.THRESH_BINARY);
    } else {
      gcMask = new cv.Mat.zeros(rows, cols, cv.CV_8UC1);
      bgdModel = new cv.Mat();
      fgdModel = new cv.Mat();
      const rect = new cv.Rect(10, 10, Math.max(cols - 20, 1), Math.max(rows - 20, 1));
      cv.grabCut(src, gcMask, rect, bgdModel, fgdModel, grabCutIterations, cv.GC_INIT_WITH_RECT);
      baseMask = binaryMaskFromGrabcut(gcMask);
    }

    contours = new cv.MatVector();
    hierarchy = new cv.Mat();
    cv.findContours(baseMask, contours, hierarchy, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_SIMPLE);

    if (!contours.size()) {
      throw new Error("No subject contour found. Try another image or provide a base mask.");
    }

    let maxIndex = 0;
    let maxArea = 0;
    for (let i = 0; i < contours.size(); i += 1) {
      const c = contours.get(i);
      const area = cv.contourArea(c);
      if (area > maxArea) {
        maxArea = area;
        maxIndex = i;
      }
    }

    contour = contours.get(maxIndex);
    approx = new cv.Mat();
    const epsilon = simplifyFactor * cv.arcLength(contour, true);
    cv.approxPolyDP(contour, approx, epsilon, true);

    roughMask = new cv.Mat.zeros(rows, cols, cv.CV_8UC1);
    polyPoints = new cv.Mat(approx.rows, 1, cv.CV_32SC2);

    for (let i = 0; i < approx.rows; i += 1) {
      const x = approx.data32S[i * 2] + getRandomInt(-roughness, roughness);
      const y = approx.data32S[i * 2 + 1] + getRandomInt(-roughness, roughness);
      polyPoints.data32S[i * 2] = Math.max(0, Math.min(cols - 1, x));
      polyPoints.data32S[i * 2 + 1] = Math.max(0, Math.min(rows - 1, y));
    }

    polyVector = new cv.MatVector();
    polyVector.push_back(polyPoints);
    cv.fillPoly(roughMask, polyVector, new cv.Scalar(255));

    return roughMask;
  } finally {
    if (baseMask) baseMask.delete();
    if (gcMask) gcMask.delete();
    if (bgdModel) bgdModel.delete();
    if (fgdModel) fgdModel.delete();
    if (contour) contour.delete();
    if (approx) approx.delete();
    if (hierarchy) hierarchy.delete();
    if (contours) contours.delete();
    if (polyPoints) polyPoints.delete();
    if (polyVector) polyVector.delete();
  }
}

function applyAlphaMask(inputCanvas, maskCanvas, outputCanvas) {
  outputCanvas.width = inputCanvas.width;
  outputCanvas.height = inputCanvas.height;

  const inCtx = inputCanvas.getContext("2d", { willReadFrequently: true });
  const maskCtx = maskCanvas.getContext("2d", { willReadFrequently: true });
  const outCtx = outputCanvas.getContext("2d");

  const source = inCtx.getImageData(0, 0, inputCanvas.width, inputCanvas.height);
  const mask = maskCtx.getImageData(0, 0, maskCanvas.width, maskCanvas.height);

  for (let i = 0; i < source.data.length; i += 4) {
    source.data[i + 3] = mask.data[i];
  }
  outCtx.putImageData(source, 0, 0);
}

async function runCutter() {
  if (!state.imageBitmap || !state.cvReady) {
    return;
  }

  const roughness = Number(els.roughness.value);
  const simplifyFactor = Number(els.simplifyFactor.value);
  const grabCutIterations = Number(els.grabCutIterations.value);

  setStatus("Processing image...");
  els.runButton.disabled = true;

  let src = null;
  let baseMask = null;
  let roughMask = null;

  try {
    drawBitmapToCanvas(state.imageBitmap, els.inputCanvas);
    src = cv.imread(els.inputCanvas);

    if (state.baseMaskBitmap) {
      const tempCanvas = document.createElement("canvas");
      drawBitmapToCanvas(state.baseMaskBitmap, tempCanvas);
      const maskCtx = tempCanvas.getContext("2d");
      const resized = document.createElement("canvas");
      resized.width = src.cols;
      resized.height = src.rows;
      resized.getContext("2d").drawImage(tempCanvas, 0, 0, resized.width, resized.height);
      baseMask = cv.imread(resized);
      maskCtx.clearRect(0, 0, tempCanvas.width, tempCanvas.height);
    }

    roughMask = createRoughMask(src, baseMask, roughness, simplifyFactor, grabCutIterations);
    els.maskCanvas.width = src.cols;
    els.maskCanvas.height = src.rows;
    cv.imshow(els.maskCanvas, roughMask);

    applyAlphaMask(els.inputCanvas, els.maskCanvas, els.cutoutCanvas);

    state.maskBlob = await canvasToBlob(els.maskCanvas);
    state.cutoutBlob = await canvasToBlob(els.cutoutCanvas);
    els.downloadMask.disabled = false;
    els.downloadCutout.disabled = false;

    setStatus("Done. Use the download buttons to save your PNG files.");
  } catch (err) {
    console.error(err);
    setStatus(err.message || "Processing failed.", true);
  } finally {
    if (src) src.delete();
    if (baseMask) baseMask.delete();
    if (roughMask) roughMask.delete();
    updateRunState();
  }
}

function initializeOpenCv() {
  const timeoutMs = 30000;
  const started = Date.now();

  const waitForCv = () => {
    if (!window.cv) {
      if (Date.now() - started > timeoutMs) {
        els.cvStatus.textContent = "OpenCV failed to load. Refresh the page.";
        els.cvStatus.classList.add("is-error");
        return;
      }
      requestAnimationFrame(waitForCv);
      return;
    }

    cv.onRuntimeInitialized = () => {
      state.cvReady = true;
      els.cvStatus.textContent = "OpenCV ready.";
      els.cvStatus.classList.remove("is-error");
      updateRunState();
    };

    if (cv.Mat) {
      state.cvReady = true;
      els.cvStatus.textContent = "OpenCV ready.";
      els.cvStatus.classList.remove("is-error");
      updateRunState();
    }
  };

  waitForCv();
}

els.sampleSelect.addEventListener("change", async (event) => {
  const url = event.target.value;
  if (!url) {
    return;
  }
  try {
    state.imageBitmap = await loadBitmapFromUrl(url);
    drawBitmapToCanvas(state.imageBitmap, els.inputCanvas);
    setStatus("Sample loaded.");
    updateRunState();
  } catch (err) {
    console.error(err);
    setStatus(err.message || "Failed to load sample image.", true);
  }
});

els.imageUpload.addEventListener("change", async (event) => {
  const [file] = event.target.files || [];
  if (!file) {
    return;
  }
  try {
    state.imageBitmap = await fileToBitmap(file);
    drawBitmapToCanvas(state.imageBitmap, els.inputCanvas);
    setStatus("Uploaded image loaded.");
    updateRunState();
  } catch (err) {
    console.error(err);
    setStatus("Could not read uploaded image.", true);
  }
});

els.baseMaskUpload.addEventListener("change", async (event) => {
  const [file] = event.target.files || [];
  if (!file) {
    state.baseMaskBitmap = null;
    return;
  }
  try {
    state.baseMaskBitmap = await fileToBitmap(file);
    setStatus("Base mask loaded. It will override GrabCut.");
  } catch (err) {
    console.error(err);
    state.baseMaskBitmap = null;
    setStatus("Could not read uploaded base mask.", true);
  }
});

els.runButton.addEventListener("click", runCutter);

els.downloadMask.addEventListener("click", () => {
  if (!state.maskBlob) {
    return;
  }
  downloadBlob(state.maskBlob, `${sanitizePrefix(els.outputPrefix.value)}_rough_mask.png`);
});

els.downloadCutout.addEventListener("click", () => {
  if (!state.cutoutBlob) {
    return;
  }
  downloadBlob(state.cutoutBlob, `${sanitizePrefix(els.outputPrefix.value)}_rough_cutout.png`);
});

setupRangeOutputs();
initializeOpenCv();
updateRunState();
