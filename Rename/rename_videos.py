from pathlib import Path

# Suffix attached to your original downloaded filenames
OLD_SUFFIX = " - Viewer - Infosys Springboard"
MAPPING_FILE = "video_names.txt"


def clean_filename(name: str) -> str:
    """Removes invalid characters for Windows/Linux/macOS filenames."""
    invalid_chars = ['<', '>', ':', '"', '/', '\\', '|', '?', '*']
    for char in invalid_chars:
        name = name.replace(char, "")
    return name.strip()


def rename_videos(folder_path: Path):
    txt_path = folder_path / MAPPING_FILE
    if not txt_path.exists():
        print(f"Error: Could not find '{MAPPING_FILE}' in {folder_path}")
        return

    # Parse mapping file into a lookup dictionary
    # Key: original base title | Value: formatted new title (e.g., "3.2. Compliments...")
    title_map = {}
    expected_filenames = set()

    with open(txt_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue

            parts = line.split(". ", 1)
            if len(parts) == 2:
                prefix, title = parts
                formatted_name = f"{prefix}. {title.strip()}"
                sanitized_title = clean_filename(formatted_name)
                
                title_map[title.strip().lower()] = sanitized_title
                expected_filenames.add(sanitized_title.lower())

    # Tracking sets/lists for summary output
    renamed_files = []
    already_correct_files = []
    found_expected_titles = set()
    extra_files = []

    # Process files in directory
    for video_file in folder_path.iterdir():
        # Ignore subdirectories, the mapping text file, and python scripts
        if video_file.is_dir() or video_file.name == MAPPING_FILE or video_file.suffix == ".py":
            continue

        filename_stem = video_file.stem.strip()

        # 1. Check if file is already correctly renamed
        if filename_stem.lower() in expected_filenames:
            already_correct_files.append(video_file.name)
            found_expected_titles.add(filename_stem.lower())
            continue

        # 2. Check if the filename contains the target suffix to rename
        if OLD_SUFFIX.lower() in filename_stem.lower():
            # Extract base title before the suffix
            base_title = filename_stem.split(OLD_SUFFIX)[0].strip()

            if base_title.lower() in title_map:
                new_title = title_map[base_title.lower()]
                new_filename = f"{new_title}{video_file.suffix}"
                new_file_path = folder_path / new_filename

                try:
                    video_file.rename(new_file_path)
                    renamed_files.append((video_file.name, new_filename))
                    found_expected_titles.add(new_title.lower())
                except Exception as e:
                    print(f"ERROR renaming '{video_file.name}': {e}")
            else:
                extra_files.append(video_file.name)
        else:
            # File doesn't match expected names and doesn't have the suffix
            extra_files.append(video_file.name)

    # Calculate missing expected files
    missing_titles = [
        title_map[k] for k in title_map if title_map[k].lower() not in found_expected_titles
    ]

    # --- SUMMARY OUTPUT ---
    print("\n" + "=" * 50)
    print("                EXECUTION SUMMARY               ")
    print("=" * 50)

    print(f"\n1. SUCCESSFULLY RENAMED ({len(renamed_files)}):")
    if renamed_files:
        for old_name, new_name in renamed_files:
            print(f"   [+] '{old_name}' -> '{new_name}'")
    else:
        print("   None")

    print(f"\n2. ALREADY RENAMED PROPERLY ({len(already_correct_files)}):")
    if already_correct_files:
        for file in already_correct_files:
            print(f"   [✓] {file}")
    else:
        print("   None")

    print(f"\n3. EXTRA FILES (NOT IN LIST) ({len(extra_files)}):")
    if extra_files:
        for file in extra_files:
            print(f"   [?] {file}")
    else:
        print("   None")

    print(f"\n4. MISSING FILES (LISTED IN TXT BUT NOT FOUND) ({len(missing_titles)}):")
    if missing_titles:
        for title in missing_titles:
            print(f"   [!] {title}")
    else:
        print("   None")

    print("\n" + "=" * 50)


if __name__ == "__main__":
    current_directory = Path(".")
    rename_videos(current_directory)