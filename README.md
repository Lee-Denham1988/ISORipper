# Disc to ISO Ripper

A lightweight, cross-platform Python GUI tool for creating `.iso` disk images directly from physical CDs and DVDs. Built using Python's standard `tkinter` library with zero third-party dependencies.

## Features

* **Cross-Platform:** Works on Windows, Linux, and macOS.
* **Zero Dependencies:** Uses only Python built-in modules (`tkinter`, `threading`, `platform`, `os`).
* **Non-Blocking UI:** Runs disk read/write operations on a background thread so the window stays responsive.
* **Live Progress & Cancellation:** Tracks copied megabytes in real time and safely cleans up partial files if cancelled.

## Requirements

* **Python 3.6+** (with `tkinter` installed)
* **Administrator / Root privileges** (required by your OS to read raw sectors from hardware drives)

## Usage

Save the script as `iso_ripper.py` and run it with elevated permissions for your operating system:

### Windows
1. Open **Command Prompt** or **PowerShell** as **Administrator**.
2. Run the script:
   ```bash
   python iso_ripper.py
   ```
3. Verify the drive path matches your optical drive letter (e.g., `\\.\D:` or `\\.\E:`).

### Linux
1. Open a terminal and run:
   ```bash
   sudo python3 iso_ripper.py
   ```
2. Your optical drive is typically `/dev/sr0` (check with `lsblk` if unsure).

### macOS
1. Find your optical drive identifier (e.g., `/dev/disk2`) using `diskutil list`.
2. Unmount the disc volume without ejecting it:
   ```bash
   diskutil unmountDisk /dev/disk2
   ```
3. Run the script with `sudo`:
   ```bash
   sudo python3 iso_ripper.py
   ```

## Step-by-Step Instructions

1. Insert a data CD or DVD into your optical drive.
2. Launch the application with administrator/root privileges.
3. Confirm or edit the **Optical Drive Path**.
4. Click **Browse...** to choose where to save the `.iso` file.
5. Click **Create ISO** and wait for the completion prompt.

## Limitations

* **Copy-Protected Media:** Commercial DVD/Blu-ray movies encrypted with CSS, AACS, or similar DRM will fail or produce unreadable `.iso` files.
* **Audio CDs:** Red Book audio CDs do not use a standard data sector layout (`2048 bytes/sector`) and cannot be ripped to `.iso` with raw sector reads.
* **Scratched Discs:** Read errors on damaged media will halt the process rather than skipping bad sectors.

## License

This project is open-source and available under the [MIT License](https://opensource.org).
