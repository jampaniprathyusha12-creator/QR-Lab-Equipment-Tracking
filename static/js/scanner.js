
let html5QrCode = null;
let scannerRunning = false;

const message = document.getElementById("scan-message");
const startButton = document.getElementById("startScanner");
const stopButton = document.getElementById("stopScanner");

async function startScanner() {

    if (scannerRunning) return;

    try {
        html5QrCode = new Html5Qrcode("reader");

        const cameras = await Html5Qrcode.getCameras();

        if (!cameras || cameras.length === 0) {
            message.textContent = "No camera found.";
            return;
        }

        const cameraId = cameras[0].id;

        await html5QrCode.start(
            cameraId,
            {
                fps: 10,
                qrbox: { width: 250, height: 250 }
            },

            async (decodedText) => {
                message.textContent = "QR code detected! Opening equipment details...";

                await stopScanner();

                try {
                    const scannedUrl = new URL(decodedText);

                    if (
                        scannedUrl.origin !== window.location.origin ||
                        !/^\/equipment\/\d+$/.test(scannedUrl.pathname)
                    ) {
                        message.textContent = "Invalid equipment QR code.";
                        return;
                    }

                    window.location.href =
                        scannedUrl.pathname + scannedUrl.search;
                } catch (error) {
                    message.textContent = "Invalid QR code.";
                }
            },

            () => { }
        );

        scannerRunning = true;
        message.textContent = "Scanner is active. Point your camera at a QR code.";

    } catch (error) {
        message.textContent = "Unable to access camera. Check camera permission.";
    }
}

async function stopScanner() {

    if (html5QrCode && scannerRunning) {
        await html5QrCode.stop();
        html5QrCode.clear();
        scannerRunning = false;
        message.textContent = "Scanner stopped.";
    }
}

startButton.addEventListener("click", startScanner);
stopButton.addEventListener("click", stopScanner);
