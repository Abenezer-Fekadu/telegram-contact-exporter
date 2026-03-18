# Telegram to vCard (VCF) Exporter

A robust Python script that converts Telegram JSON contact exports into a universally compatible vCard (`.vcf`) file. This script is specifically designed to bypass strict iOS (iPhone) and Android import restrictions by aggressively sanitizing names, removing breaking characters (like emojis and hidden control codes), and properly formatting phone numbers.

## Features
- **Universal Compatibility:** Generates a clean `vCard 3.0` file that imports flawlessly on iOS 16/17/18+ and Android devices.
- **Emoji & Symbol Sanitization:** Strips emojis and invisible zero-width spaces from contact names that typically cause Apple/Android parser crashes.
- **Smart Phone Number Formatting:** 
  - Automatically converts `00` international prefixes to `+`.
  - Converts local Ethiopian numbers starting with `0` (e.g., `09...`) to `+251`.
  - Cleans up visual separators (spaces, dashes, parentheses).
- **Safe Fallbacks:** If a contact's name consists entirely of emojis, the script assigns a fallback name (`"Contact"`) to prevent empty-name crashes.

## Usage Instructions

### 1. Export your Telegram Contacts
1. Open **Telegram Desktop**.
2. Go to **Settings** > **Advanced** > **Export Telegram data**.
3. Select **Contacts** (uncheck everything else to save time).
4. Under **Location and format**, ensure the format is set to **Machine-readable JSON**.
5. Click **Export**.

### 2. Run the Script
Move your exported `result.json` file into the same directory as this script. Then run the script via terminal:

```bash
python telegram_to_vcf.py
```

By default, the script looks for `result.json` and outputs `iphone_contacts.vcf`.

**Custom Input/Output:**
If your file has a different name, use the `-i` and `-o` flags:
```bash
python telegram_to_vcf.py -i my_contacts.json -o my_new_contacts.vcf
```

### 3. Import to your Phone
- **iPhone:** AirDrop or email the generated `.vcf` file to yourself. Tap the file, and iOS Contacts will instantly prompt you to "Add All Contacts."
- **Android:** Send the file to your device and open it via your Contacts app to import.
