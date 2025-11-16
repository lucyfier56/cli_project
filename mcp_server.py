from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.prompts import base
from pydantic import Field
mcp = FastMCP("DocumentMCP", log_level="ERROR")


docs = {
    "deposition.md": "This deposition covers the testimony of Angela Smith, P.E.",
    "report.pdf": "The report details the state of a 20m condenser tower.",
    "financials.docx": "These financials outline the project's budget and expenditures.",
    "outlook.pdf": "This document presents the projected future performance of the system.",
    "plan.md": "The plan outlines the steps for the project's implementation.",
    "spec.txt": "These specifications define the technical requirements for the equipment.",
}

#Write a tool to read a doc

@mcp.tool(
    name="read_doc_contents",
    description="Reads the contents of a document given its name."
)

def read_doc_contents(doc_id: str = Field (description="id of the doc to read")) -> str: 
    """Reads the contents of a document given its name."""
    return docs.get(doc_id, "Document not found.")

#Write a tool to edit a doc

@mcp.tool(
    name="edit_doc_contents",
    description="Edits the contents of a document by replacing the content with new content."
)
def edit_doc_contents(
    doc_id: str = Field(description="id of the doc to edit"),
    old_content: str = Field(description="old content of the doc"),
    new_content: str = Field(description="new content for the doc")
) -> str:
    """Edits the contents of a document given its name and new content."""
    if doc_id in docs:
        docs[doc_id] = new_content
        return "Document updated successfully."
    else:
        return "Document not found."
    
    
#Write a resource to return all doc id'

@mcp.resource(
    "docs://documents",
    mime_type="application/json",
    
)
def lis_docs() -> list[str]:
    """Returns a list of all document IDs."""
    return list(docs.keys())


#Write a resource to return the contents of a particular doc
@mcp.resource(
    "docs://document/{doc_id}/{doc_type}",
    mime_type="text/plain",
)
def fetch_doc(doc_id: str, doc_type) -> str:
    """Returns the contents of a particular document given its ID."""
    return docs.get(doc_id, "Document not found.")

#Write a prompt to rewrite a doc in markdown format
@mcp.prompt(
    name="format",
    description="Rewrites a document in markdown format."
)
def format_doc(
    doc_id: str = Field(description="id of the doc to format")
    ):

    prompt = f"""Rewrite the following document in markdown format:
    the id of the document is {doc_id}
    add in the headers and bullet points where necessary.
    use the 'edit_document' tool to update the document contents.
    """
    return [base.UserMessage(content=prompt)]

# TODO: Write a prompt to summarize a doc


if __name__ == "__main__":
    mcp.run(transport="stdio")
