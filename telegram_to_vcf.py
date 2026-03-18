import json
import re
import argparse
import sys


def sanitize_name(name):
    """
    Strips emojis, control characters, and special symbols from a name.
    Keeps letters from any language (Amharic, English, etc.), numbers, spaces, dots, and dashes.
    """
    if not name:
        return ""
    # Remove anything that isn't a word character (letters/numbers), whitespace, dot, or dash.
    # This automatically strips emojis and invisible control characters.
    clean = re.sub(r"[^\w\s\-\.]", "", str(name), flags=re.UNICODE)
    # Replace multiple spaces with a single space
    clean = re.sub(r"\s+", " ", clean)
    return clean.strip()


def normalize_phone_number(phone):
    """
    Normalizes a phone number for vCard standard (E.164).
    """
    if not phone:
        return ""

    # Extremely aggressive sanitization: strip everything except digits and +
    clean_phone = re.sub(r"[^\d+]", "", str(phone))

    if not clean_phone:
        return ""

    # Rule 1: Starts with '00' -> Replace with '+'
    if clean_phone.startswith("00"):
        return "+" + clean_phone[2:]

    # Rule 2: Starts with '+' -> Keep as is
    elif clean_phone.startswith("+"):
        return clean_phone

    # Rule 3: Starts with '0' (but not '00') -> Convert to Ethiopian format (+251)
    elif clean_phone.startswith("0"):
        return "+251" + clean_phone[1:]

    # Fallback: Just return the cleaned number (might be missing country code)
    if len(clean_phone) == 9 and clean_phone.startswith("9"):
        return "+251" + clean_phone

    return clean_phone


def create_vcard(first_name, last_name, phone_number):
    """
    Creates a universally compatible vCard (vcf) version 3.0 formatted string.
    """
    first = sanitize_name(first_name)
    last = sanitize_name(last_name)

    if not first and not last:
        # If the name was entirely emojis or empty, use the phone number so the contact isn't blank
        first = "Contact"
        last = phone_number

    full_name = f"{first} {last}".strip()

    # Apply strict but universal vCard formatting.
    # We DO NOT use Apple proprietary tags or PRODID to ensure universal compatibility.
    vcard = [
        "BEGIN:VCARD",
        "VERSION:3.0",
        f"N:{last};{first};;;",
        f"FN:{full_name}",
        f"TEL;TYPE=CELL:{phone_number}",
        "END:VCARD",
    ]

    # iOS STRICTLY requires \r\n (Carriage Return + Line Feed) at the end of every line
    return "\r\n".join(vcard) + "\r\n"


def main():
    parser = argparse.ArgumentParser(
        description="Convert Telegram JSON contacts to iPhone vCard (.vcf)"
    )
    parser.add_argument(
        "-i", "--input", default="result.json", help="Input Telegram JSON file"
    )
    parser.add_argument(
        "-o", "--output", default="iphone_contacts.vcf", help="Output vCard file"
    )
    args = parser.parse_args()

    try:
        # Read the file
        with open(args.input, "r", encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        print(f"Error: Could not find '{args.input}'.")
        sys.exit(1)
    except UnicodeDecodeError:
        with open(args.input, "r", encoding="utf-8-sig") as f:
            data = json.load(f)
    except Exception as e:
        print(f"Error reading JSON: {e}")
        sys.exit(1)

    # Locate the contacts list
    contacts_list = []
    if isinstance(data, dict):
        if "contacts" in data and "list" in data["contacts"]:
            contacts_list = data["contacts"]["list"]
        elif "list" in data:
            contacts_list = data["list"]
        else:
            for key, value in data.items():
                if (
                    isinstance(value, list)
                    and len(value) > 0
                    and isinstance(value[0], dict)
                    and "phone_number" in value[0]
                ):
                    contacts_list = value
                    break
    elif isinstance(data, list):
        contacts_list = data

    if not contacts_list:
        print("Error: Could not locate contacts list in the JSON.")
        sys.exit(1)

    successful_contacts = 0

    # Write as standard utf-8 WITHOUT BOM (fixes Android/iOS parsing issues where they expect exactly 'BEGIN:VCARD' as the first bytes)
    # Using newline="" forces python to output our \r\n exact match without converting it.
    with open(args.output, "w", encoding="utf-8", newline="") as out_file:
        for contact in contacts_list:
            first_name = contact.get("first_name", "") or contact.get("firstName", "")
            last_name = contact.get("last_name", "") or contact.get("lastName", "")
            raw_phone = contact.get("phone_number", "") or contact.get(
                "phoneNumber", ""
            )

            if not raw_phone:
                continue

            normalized_phone = normalize_phone_number(raw_phone)
            if not normalized_phone:
                continue

            vcard_data = create_vcard(first_name, last_name, normalized_phone)
            out_file.write(vcard_data)
            successful_contacts += 1

    print(f"Success! Converted {successful_contacts} contacts.")
    if successful_contacts == 0:
        print("WARNING: 0 contacts were converted. The output file is empty.")
    else:
        print(f"Saved to '{args.output}'. You can now import this file.")


if __name__ == "__main__":
    main()
