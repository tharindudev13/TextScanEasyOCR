# TextScanEasyOCR

Scan printed pages from a phone camera, run EasyOCR, and create a searchable
PDF and text file.

## Phone camera setup

1. Connect the phone and computer to the same Wi-Fi network.
2. Start a phone IP-camera app that provides an MJPEG `/video` stream.
3. Create the local configuration file:

   ```powershell
   Copy-Item config.example.py config.py
   ```

4. Set the phone IP in `config.py`, or configure it without editing code:

   ```powershell
   $env:TEXTSCAN_PHONE_IP = "192.168.8.179"
   ```

   If the app uses a different stream URL, set the complete URL instead:

   ```powershell
   $env:TEXTSCAN_CAMERA_URL = "http://192.168.8.179:4747/video"
   ```

The scanner rotates the incoming stream 90° clockwise by default so a phone
held upright is processed in portrait orientation. Set `CAMERA_ROTATION` to
`"counterclockwise"`, `"180"`, or `"none"` in `config.py` if needed.

5. Test the connection:

   ```powershell
   python camera_test.py
   ```

6. Start scanning:

   ```powershell
   python scanner.py
   ```

Use `C` to capture a page, `F` to finish, and `Q` to cancel. Keep the page
flat, well lit, and fully visible in the preview.

### OpenCV window error

If OpenCV reports `The function is not implemented` from `imshow`, remove the
headless package and reinstall the GUI-enabled package:

```powershell
python -m pip uninstall -y opencv-python-headless
python -m pip install --force-reinstall opencv-python
```
