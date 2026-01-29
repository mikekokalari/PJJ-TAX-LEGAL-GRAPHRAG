import os
import win32com.client as win32
import pythoncom

def convert_doc_to_docx(source_dir):
    """
    Recursively finds .doc files in a directory and converts them to .docx format.

    Args:
        source_dir (str): The root directory to start scanning from.
    """
    converted_count = 0
    
    # COM objects require initialization in each thread.
    pythoncom.CoInitialize()
    word = None
    
    try:
        # Create a new instance of Word. Encapsulating in gencache ensures
        # the COM objects are created and available.
        word = win32.gencache.EnsureDispatch('Word.Application')
        word.Visible = False  # Run Word in the background
        
        abs_source_dir = os.path.abspath(source_dir)
        if not os.path.isdir(abs_source_dir):
            print(f"Error: Source directory '{abs_source_dir}' not found.")
            return

        print(f"Scanning for .doc files in '{abs_source_dir}'...")

        for root, _, files in os.walk(abs_source_dir):
            for filename in files:
                # Process only .doc files, ignoring temporary files (like ~$example.doc)
                if filename.lower().endswith('.doc') and not filename.startswith('~$'):
                    doc_path = os.path.join(root, filename)
                    docx_path = os.path.splitext(doc_path)[0] + '.docx'

                    # Skip if the .docx file already exists
                    if os.path.exists(docx_path):
                        print(f"Skipping: '{doc_path}' (DOCX already exists)")
                        continue

                    print(f"Converting: '{doc_path}'...")
                    doc = None
                    try:
                        # Open the .doc file
                        doc = word.Documents.Open(doc_path)
                        
                        # Save it in .docx format. FileFormat=16 is for wdFormatXMLDocument (.docx)
                        doc.SaveAs(docx_path, FileFormat=16)
                        converted_count += 1
                        print(f"  -> Saved: '{docx_path}'")
                    
                    except Exception as e:
                        print(f"  -> FAILED to convert '{filename}': {e}")
                    
                    finally:
                        # Ensure the document is closed, even if an error occurred.
                        if doc:
                            doc.Close(SaveChanges=0) # 0 = wdDoNotSaveChanges

    except Exception as e:
        print(f"An error occurred: {e}")
        print("Please ensure Microsoft Word is installed on this system.")
        
    finally:
        # Quit the Word application and uninitialize COM.
        if word:
            word.Quit()
        pythoncom.CoUninitialize()

    print(f"\nConversion summary: Successfully converted {converted_count} files.")

if __name__ == '__main__':
    # The directory containing the .doc files to be converted.
    TARGET_DIR = 'raw-tax-legal-db'
    convert_doc_to_docx(TARGET_DIR)
