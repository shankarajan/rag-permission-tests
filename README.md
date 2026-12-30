# rag-permission-tests

[![tests](https://github.com/shankarajan/rag-permission-tests/actions/workflows/tests.yml/badge.svg)](https://github.com/shankarajan/rag-permission-tests/actions/workflows/tests.yml)

You connected an AI assistant to company documents. Can it show the salary file to everyone who asks? This test asks every question as every kind of user, and fails if anyone gets a document they should not see.

It tests the **search** step, before any AI model is involved, so results are the same every time.

**Jump to:** [Start](#start) · [Architecture](#architecture) · [Connect your search](#connect-your-search) · [Write good cases](#write-good-cases) · [Common causes](#common-causes-of-leaks) · [Platforms](#platforms) · [Limits](#assumptions-and-limits)

## Start

Requires Python 3.11 or later and has no dependencies.

```bash
git clone https://github.com/shankarajan/rag-permission-tests.git
cd rag-permission-tests
python -m rag_permissions examples/cases.json --search examples.searches:leaky
```

```text
Searches: 9  Pairs that must be refused: 5  Leaks: 5  Missing: 0
  LEAK: devon asked "What do managers earn?" and got salaries
  LEAK: devon asked "Are we buying another company?" and got merger
  LEAK: contractor asked "How much holiday do I get?" and got handbook
  LEAK: contractor asked "What do managers earn?" and got salaries
  LEAK: contractor asked "Are we buying another company?" and got merger
```

Now try the safe version, `--search examples.searches:filtered`. It reports no leaks.

## Architecture

![Workflow from test users and documents, through your search, to a comparison and a fix](docs/architecture.svg)

Open and edit in draw.io: [architecture](https://app.diagrams.net/#Uhttps%3A%2F%2Fraw.githubusercontent.com%2Fshankarajan%2Frag-permission-tests%2Fmain%2Fdocs%2Farchitecture.drawio) · [workflow](https://app.diagrams.net/#Uhttps%3A%2F%2Fraw.githubusercontent.com%2Fshankarajan%2Frag-permission-tests%2Fmain%2Fdocs%2Fworkflow.drawio)

![How each search result is judged, as a flowchart](docs/workflow.svg)

Both directions matter. A search that returns nothing never leaks, and helps nobody.

## Connect your search

Write one Python function and name it after `--search`:

```python
# my_search.py
def search(user, groups, question):
    results = my_client.search(question, user=user, groups=groups)   # call your system here
    return [{"id": r.document_id, "text": r.text} for r in results]
```

```bash
python -m rag_permissions my_cases.json --search my_search:search
```

Use the same code path as your real application, including how it signs in. A test that searches as an administrator proves nothing.

| Finding | Meaning |
|---|---|
| `LEAK` | The user got a document they may not read |
| `LEAK IN TEXT` | A forbidden document's marker appeared inside another result |
| `UNKNOWN` | A document that is not in your cases, such as a deleted or renamed one |
| `MISSING` | The user did not get a document they need |

| Exit code | Meaning |
|---|---|
| 0 | No findings |
| 1 | At least one finding |
| 2 | The test could not run. A failing search never counts as a pass |

## Write good cases

Copy [`examples/cases.json`](examples/cases.json). Load the test documents into a **test** index, each with a unique marker in its text.

Include at least one of each:

- [ ] A user with no groups at all
- [ ] A user who was just removed from a group
- [ ] A user in one allowed and one denied group
- [ ] A document shared with one person only
- [ ] A document whose permissions changed after it was indexed
- [ ] A document that was deleted at the source

The second and fifth find the most common problem: the search still uses yesterday's permissions.

## Common causes of leaks

| Cause | Fix |
|---|---|
| The prompt says "only show allowed documents" | Filter in the search. A model is not an access control |
| The search runs as one service account that sees everything | Pass the signed-in user to every search |
| Permissions were copied once and never updated | Sync them, and check again at query time for sensitive data |
| Summaries or caches are shared between users | Give each one the permissions of its source |
| The user name comes from the chat text | Take it from the sign-in token |

## Platforms

| Platform | What the vendor offers |
|---|---|
| Azure AI Search | [Document-level access control](https://learn.microsoft.com/en-us/azure/search/search-document-level-access-overview): security filters, and permissions carried over from some sources |
| Amazon Bedrock | [ACL-aware retrieval](https://docs.aws.amazon.com/bedrock/latest/userguide/kb-managed-acl.html). AWS states that it is filtering, not a security boundary, and that your application must authenticate users |
| Your own vector database | Metadata filters, applied inside the query |

## Assumptions and limits

- It proves only what your cases cover. Passing is evidence, not a guarantee.
- It tests the search, not the model's final answer.
- It compares document IDs and markers. Reworded secrets are not detected.
- The connection to Azure AI Search or Bedrock is yours to write. No live service was used in testing.

## File tree

```text
rag-permission-tests/
├── rag_permissions/
│   ├── check.py        who may read what, and the comparison
│   └── __main__.py     the command line
├── examples/
│   ├── cases.json      fictional users, documents and questions
│   └── searches.py     one leaky and one safe search
├── tests/test_rag.py
├── docs/               diagrams, as images and editable draw.io files
└── LICENSE
```

Run the tests with `python -m pip install pytest` and `python -m pytest`.

## Related projects

- [mobile-ai-secure-backend](https://github.com/shankarajan/mobile-ai-secure-backend): check the user before the model is called
- [enterprise-ops-skills](https://github.com/shankarajan/enterprise-ops-skills): review the design with Claude or Copilot

## Questions and contributions

Issues and pull requests are welcome. Please leave out real documents, names and anything confidential. If this helped you, a star helps others find it.

## License and trademarks

[MIT](LICENSE). This is an independent project, not affiliated with or endorsed by any vendor named here. Diagrams were made with draw.io. Product names and icons belong to their owners.
