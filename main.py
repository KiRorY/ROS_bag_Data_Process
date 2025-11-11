import os
import bagProcessModule
from pathlib import Path

BAG_DIR_BASENAME = "bag_data"
OUTPUT_DIR_BASENAME = "output_data"

OUTPUT_IMG_DIR = os.path.join(OUTPUT_DIR_BASENAME, "images")
OUTPUT_NONIMG_DIR = os.path.join(OUTPUT_DIR_BASENAME, "csv")

def main():
    bag_path = Path(BAG_DIR_BASENAME)
    if not bag_path.exists():
        print(f"Err: Bag data directory not found at '{BAG_DIR_BASENAME}'")
        exit()

    bag_files = list(bag_path.glob('*.bag'))
    
    if not bag_files:
        print(f"No .bag files found in '{BAG_DIR_BASENAME}'")
    else:
        print(f"Found {len(bag_files)} bag file(s) to process.")
        for bag_file in bag_files:
            print(f"Processing {bag_file.name}")
            try:
                bagProcessModule.ProcessBagFile(str(bag_file), str(OUTPUT_IMG_DIR), str(OUTPUT_NONIMG_DIR))

            except Exception as e:
                print(f"An error occurred while processing {bag_file.name}: {e}")


if __name__ == "__main__": 
    main()
