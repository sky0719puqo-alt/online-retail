
import re
import base64
import os

def save_images_from_markdown_debug():
    """
    Debug version to extract and save just one specific image.
    """
    output_dir = 'online-retail/images'
    md_file_path = 'online-retail/eda_results.md'

    os.makedirs(output_dir, exist_ok=True)

    try:
        with open(md_file_path, 'r', encoding='utf-8') as f:
            md_content = f.read()
    except FileNotFoundError:
        print(f"Error: Markdown file not found at {md_file_path}")
        return

    # Let's try to find just the first image with a specific alt text
    alt_text_to_find = '월별 총 매출'
    # The regex is now more specific to debug
    image_regex = re.compile(r'!\\[월별 총 매출\\]\(data:image/png;base64,(.*?)\)', re.DOTALL)
    
    match = image_regex.search(md_content)

    if not match:
        print(f"DEBUG: Could not find image with alt text '{alt_text_to_find}'.")
        # Let's check if the alt text even exists
        if alt_text_to_find in md_content:
            print(f"DEBUG: Alt text '{alt_text_to_find}' exists, so the regex pattern is likely the issue.")
        else:
            print(f"DEBUG: Alt text '{alt_text_to_find}' does not exist in the file.")
        return

    print(f"Found image: {alt_text_to_find}")
    base64_data = match.group(1)
    
    # Sanitize and create filename
    sanitized_alt_text = re.sub(r'[\s/\\:*?"<>|()]', '_', alt_text_to_find)
    filename = f"{sanitized_alt_text}.png"
    filepath = os.path.join(output_dir, filename)
    
    base64_data_cleaned = "".join(base64_data.split())

    try:
        image_data = base64.b64decode(base64_data_cleaned)
        with open(filepath, 'wb') as img_file:
            img_file.write(image_data)
        print(f"Successfully saved image: {filepath}")
    except Exception as e:
        print(f"An error occurred while saving the image: {e}")

if __name__ == "__main__":
    save_images_from_markdown_debug()
