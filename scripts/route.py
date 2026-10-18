"""The source-selected, preregistered policy; caller supplies the document type."""
POLICY={'digital':'pymupdf','table':'docling','scan':'tesseract'}
def choose_engine(document_type):
    return POLICY[document_type]
if __name__=='__main__':
    import sys
    print(choose_engine(sys.argv[1]))
