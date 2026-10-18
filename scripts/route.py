"""The source-selected, preregistered policy; caller supplies the document type."""
POLICY={'digital':'pymupdf','table':'docling','scan':'tesseract'}
def choose_engine(document_type):
    return POLICY[document_type]
if __name__=='__main__':
    import sys
    print(choose_engine(sys.argv[1]))

# Derived on confirmation. Unvalidated on fresh pages. "table" means regular
# born-digital grid tables matching this experiment, not arbitrary PDF tables.
PROVISIONAL_POLICY={'digital':'pymupdf','table':'pymupdf','scan':'pymupdf4llm'}
def choose_provisional_engine(document_type):
    return PROVISIONAL_POLICY[document_type]
