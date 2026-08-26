"""Print the app's OpenAPI schema as JSON on stdout.

Used by the frontend build to generate TypeScript types for API resources
(`openapi-typescript`) instead of hand-maintaining duplicate type
definitions in `api-client.ts` — see ticket 07.
"""

import json
import sys

from writing_workspace.app import app


def main() -> None:
    json.dump(app.openapi(), sys.stdout, indent=2)


if __name__ == "__main__":
    main()
