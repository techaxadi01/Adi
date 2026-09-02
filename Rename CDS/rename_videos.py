import os
import re

# ================= CONFIGURATION =================
# Name of the mapping text file located in the root (where script runs)
MAPPING_FILE_NAME = "mappings.txt"

# Video extensions to scan
VIDEO_EXTENSIONS = {".mp4", ".mkv", ".avi", ".mov", ".wmv", ".flv"}

# Set to True to preview changes without modifying files on disk.
DRY_RUN = False
# =================================================


def load_mappings(txt_path):
    """
    Reads target names from text file located in root.
    Returns a dict: PREFIX (e.g., 'R1', 'M10', 'GA2') -> Full Target Name
    """
    mappings = {}
    if not os.path.exists(txt_path):
        print(f"\n[Error] Mapping file '{txt_path}' not found in root directory!")
        return mappings

    with open(txt_path, "r", encoding="utf-8") as f:
        for line in f:
            clean_line = line.strip()
            if not clean_line:
                continue

            # Extracts leading prefix: letters + numbers (e.g., 'R1', 'M12', 'GA3')
            match = re.match(r"^([a-zA-Z]+\d+)", clean_line)
            if match:
                prefix = match.group(1).upper()
                mappings[prefix] = clean_line

    return mappings


def get_video_directory():
    """Prompts the user for the video folder path and validates it."""
    while True:
        user_input = input("\nEnter the path to the video directory: ").strip()
        # Remove surrounding quotes if user drags and drops a folder into terminal
        clean_path = user_input.strip("'\"")

        if os.path.isdir(clean_path):
            return clean_path
        else:
            print("[Error] Invalid directory! Please enter a valid folder path.")


def parse_file_prefix(filename):
    """
    Extracts subject prefix and number from video filename.
    Examples:
      'r1.mp4'      -> 'R1'
      'R01.mkv'     -> 'R1'
      'ga2_v2.mp4'  -> 'GA2'
      '123.mp4'     -> None
    """
    name_without_ext = os.path.splitext(filename)[0]
    # Matches starting letters, optional spaces/underscores, followed by numbers
    match = re.match(r"^([a-zA-Z]+)[\s_]*0*(\d+)", name_without_ext)
    if match:
        letters = match.group(1).upper()
        number = match.group(2)
        return f"{letters}{number}"
    return None


def process_renaming():
    # 1. Locate text file in root (script's directory)
    script_dir = os.path.dirname(os.path.abspath(__file__))
    mapping_path = os.path.join(script_dir, MAPPING_FILE_NAME)

    mappings = load_mappings(mapping_path)
    if not mappings:
        print("No mappings loaded. Exiting.")
        return

    # 2. Ask user for video directory
    video_dir = get_video_directory()

    # 3. Find video files
    all_files = os.listdir(video_dir)
    video_files = [f for f in all_files if os.path.splitext(f)[1].lower() in VIDEO_EXTENSIONS]

    renamed_count = 0
    already_correct = []
    missing_prefixes = set(mappings.keys())
    unmatched_files = []

    print("\n" + "=" * 50)
    print("           VIDEO FILE RENAMING REPORT           ")
    print("=" * 50 + "\n")

    for filename in video_files:
        name_without_ext, ext = os.path.splitext(filename)

        # Check if file is ALREADY renamed correctly
        if name_without_ext in mappings.values():
            already_correct.append(filename)
            # Mark corresponding prefix as satisfied
            for prefix, full_name in mappings.items():
                if full_name == name_without_ext:
                    missing_prefixes.discard(prefix)
            continue

        # Extract prefix from video file
        file_prefix = parse_file_prefix(filename)

        # STRICT PREFIX CHECK: Only rename if EXACT prefix match exists (e.g., R1 == R1)
        if file_prefix and file_prefix in mappings:
            target_base_name = mappings[file_prefix]
            new_filename = f"{target_base_name}{ext}"

            old_path = os.path.join(video_dir, filename)
            new_path = os.path.join(video_dir, new_filename)

            if DRY_RUN:
                print(f"[DRY RUN] Would rename: '{filename}' --> '{new_filename}'")
            else:
                os.rename(old_path, new_path)
                print(f"[RENAMED] '{filename}' --> '{new_filename}'")

            renamed_count += 1
            missing_prefixes.discard(file_prefix)
        else:
            # Files like 'ga1.mp4' when text file has 'R1' go here!
            unmatched_files.append(filename)

    # --- SUMMARY REPORTS ---
    print("\n" + "-" * 50)
    print("SUMMARY")
    print("-" * 50)
    print(f"Total processed/renamed: {renamed_count}")

    # 1. Already Correct
    if already_correct:
        print(f"\n[ALREADY CORRECTLY RENAMED] ({len(already_correct)} files):")
        for f in already_correct:
            print(f"  • {f}")

    # 2. Extra / Unmatched Files (e.g., ga1.mp4 when target is R1)
    if unmatched_files:
        print(f"\n[EXTRA / UNMATCHED FILES] ({len(unmatched_files)} files):")
        for f in unmatched_files:
            print(f"  • {f}")

    # 3. Missing Files (Listed in txt file but no video file found with matching prefix)
    if missing_prefixes:
        print(f"\n[MISSING FILES] ({len(missing_prefixes)} missing in directory):")
        for prefix in sorted(missing_prefixes, key=lambda x: (re.sub(r'\d+', '', x), int(re.search(r'\d+', x).group()) if re.search(r'\d+', x) else 0)):
            print(f"  • {prefix} --> '{mappings[prefix]}'")

    print("\nDone!")


if __name__ == "__main__":
    process_renaming()
    input()
