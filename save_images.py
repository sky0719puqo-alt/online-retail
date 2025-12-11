import re
import base64
import os

def save_images_from_markdown():
    """
    Extracts base64 encoded images from a markdown file and saves them as PNG files.
    """
    output_dir = 'online-retail/images'
    md_file_path = 'online-retail/eda_results.md'

    # 1. Create directory
    try:
        os.makedirs(output_dir, exist_ok=True)
        print(f"Directory '{output_dir}' created or already exists.")
    except OSError as e:
        print(f"Error creating directory {output_dir}: {e}")
        return

    # 2. Read markdown file
    try:
        with open(md_file_path, 'r', encoding='utf-8') as f:
            md_content = f.read()
        print("---" + " Successfully read markdown file. Content sample: ---")
        print(md_content[:1000]) # Print first 1000 chars for better inspection
        print("---------------------------------------------------------")

    except FileNotFoundError:
        print(f"Error: Markdown file not found at {md_file_path}")
        return
    
    # 3. Find all base64 images using a corrected regex
    # Pattern looks for ![alt-text](data:image/png;base64,....)
    image_regex = re.compile(r'!\[(.*?)](data:image/png;base64,(.*))', re.DOTALL)
    matches = image_regex.findall(md_content)

    if not matches:
        print("No base64 PNG images found in the markdown file.")
        return

    print(f"Found {len(matches)} images to save.")

    # 4. Decode and save each image
    for i, (alt_text, base64_data) in enumerate(matches):
        # Sanitize the alt_text to create a valid filename
        sanitized_alt_text = re.sub(r'[\s/\\:*?"<>|()]', '_', alt_text)
        filename = f"{sanitized_alt_text}.png"
        filepath = os.path.join(output_dir, filename)
        
        # Remove any newlines or spaces from the base64 data
        base64_data_cleaned = "".join(base64_data.split())

        try:
            # Decode the base64 string
            image_data = base64.b64decode(base64_data_cleaned)
            
            # Write the image data to a file
            with open(filepath, 'wb') as img_file:
                img_file.write(image_data)
            print(f"Successfully saved image: {filepath}")
            
        except base64.binascii.Error as e:
            print(f"Error decoding base64 for '{alt_text}'. Skipping. Details: {e}")
        except Exception as e:
            print(f"An error occurred while saving '{filepath}'. Skipping. Details: {e}")

if __name__ == "__main__":
    save_images_from_markdown()
