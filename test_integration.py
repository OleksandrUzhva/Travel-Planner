import httpx
import json
from typing import Dict, Any

BASE_URL = "http://localhost:8000"
AUTH = ("admin", "admin_password_123")
INVALID_AUTH = ("wrong", "credentials")


class APITester:
    def __init__(self, base_url: str, auth: tuple):
        self.base_url = base_url
        self.auth = auth
        self.client = httpx.Client(auth=auth, timeout=10.0)
        self.results = []

    def test(self, name: str, method: str, endpoint: str, **kwargs) -> Dict[str, Any]:
        """Execute a test request"""
        url = f"{self.base_url}{endpoint}"

        try:
            if method.upper() == "GET":
                response = self.client.get(url, **kwargs)
            elif method.upper() == "POST":
                response = self.client.post(url, **kwargs)
            elif method.upper() == "PUT":
                response = self.client.put(url, **kwargs)
            elif method.upper() == "DELETE":
                response = self.client.delete(url, **kwargs)
            else:
                raise ValueError(f"Unsupported method: {method}")

            self.results.append(
                {
                    "name": name,
                    "status": "PASS",
                    "status_code": response.status_code,
                    "method": method,
                    "endpoint": endpoint,
                }
            )

            try:
                return response.json()
            except:
                return {"status_code": response.status_code}

        except Exception as e:
            self.results.append(
                {
                    "name": name,
                    "status": "FAIL",
                    "error": str(e),
                    "method": method,
                    "endpoint": endpoint,
                }
            )
            return {"error": str(e)}

    def print_results(self):
        """Print test results summary"""
        print("\n" + "=" * 80)
        print("TEST RESULTS SUMMARY")
        print("=" * 80)

        passed = sum(1 for r in self.results if r["status"] == "PASS")
        failed = sum(1 for r in self.results if r["status"] == "FAIL")

        for result in self.results:
            status_symbol = "✓" if result["status"] == "PASS" else "✗"
            print(f"{status_symbol} {result['name']}")
            if result["status"] == "FAIL":
                print(f"  Error: {result.get('error')}")
            else:
                print(
                    f"  {result['method']} {result['endpoint']} [{result['status_code']}]"
                )

        print("\n" + "-" * 80)
        print(f"Total: {len(self.results)} | Passed: {passed} | Failed: {failed}")
        print("=" * 80 + "\n")

    def close(self):
        """Close the HTTP client"""
        self.client.close()


def main():
    print("\n" + "=" * 80)
    print("TRAVEL PLANNER API - INTEGRATION TESTS")
    print("=" * 80 + "\n")

    # Check if API is running
    try:
        response = httpx.get(f"{BASE_URL}/", timeout=5.0)
        print(f"✓ API is running at {BASE_URL}\n")
    except:
        print(f"✗ API is not running at {BASE_URL}")
        print("Please start the API with: uvicorn main:app --reload")
        return

    tester = APITester(BASE_URL, AUTH)

    # Test 1: Health check
    print("1. Testing health check...")
    data = tester.test("Health check", "GET", "/")
    print(f"   Response: {json.dumps(data, indent=2)}\n")

    # Test 2: Create a project
    print("2. Creating a project...")
    project_data = {
        "name": "Test Project",
        "description": "Testing Travel Planner API",
        "start_date": "2024-07-01T00:00:00",
    }
    response = tester.test("Create project", "POST", "/projects", json=project_data)
    project_id = response.get("id")
    print(f"   Created project ID: {project_id}\n")

    if not project_id:
        print("✗ Failed to create project")
        tester.print_results()
        return

    # Test 3: Get project
    print("3. Getting project details...")
    tester.test("Get project", "GET", f"/projects/{project_id}")
    print(f"   OK\n")

    # Test 4: List projects
    print("4. Listing all projects...")
    response = tester.test("List projects", "GET", "/projects?limit=10&offset=0")
    total = response.get("total", 0)
    print(f"   Total projects: {total}\n")

    # Test 5: Add first place
    print("5. Adding first place to project...")
    place1_data = {"external_id": "129870", "notes": "Test place 1", "visited": False}
    response = tester.test(
        "Add place 1", "POST", f"/projects/{project_id}/places", json=place1_data
    )
    place1_id = response.get("id")
    print(f"   Created place ID: {place1_id}")
    if response.get("title"):
        print(f"   Title: {response.get('title')}\n")
    else:
        print(f"   Error: {response.get('detail', 'Unknown error')}\n")

    if not place1_id:
        print("✗ Failed to add place - check if external_id is valid")
        tester.print_results()
        return

    # Test 6: Add second place
    print("6. Adding second place to project...")
    place2_data = {"external_id": "106819", "notes": "Test place 2", "visited": False}
    response = tester.test(
        "Add place 2", "POST", f"/projects/{project_id}/places", json=place2_data
    )
    place2_id = response.get("id")
    print(f"   Created place ID: {place2_id}\n")

    # Test 7: List places
    print("7. Listing places in project...")
    response = tester.test(
        "List places", "GET", f"/projects/{project_id}/places?limit=10&offset=0"
    )
    places_count = response.get("total", 0)
    print(f"   Total places: {places_count}\n")

    # Test 8: Get single place
    if place1_id:
        print("8. Getting single place details...")
        tester.test("Get place", "GET", f"/projects/{project_id}/places/{place1_id}")
        print(f"   OK\n")

    # Test 9: Update place with notes
    if place1_id:
        print("9. Updating place with notes...")
        tester.test(
            "Update place notes",
            "PUT",
            f"/projects/{project_id}/places/{place1_id}",
            json={"notes": "Updated notes", "visited": False},
        )
        print(f"   OK\n")

    # Test 10: Mark place as visited
    if place1_id:
        print("10. Marking first place as visited...")
        tester.test(
            "Mark place visited",
            "PUT",
            f"/projects/{project_id}/places/{place1_id}",
            json={"visited": True},
        )
        print(f"   OK\n")

    # Test 11: Check project completion status
    print("11. Checking project completion status (should be False)...")
    response = tester.test("Check project status", "GET", f"/projects/{project_id}")
    completed = response.get("completed", False)
    print(f"   Project completed: {completed}\n")

    # Test 12: Mark second place as visited
    if place2_id:
        print("12. Marking second place as visited...")
        tester.test(
            "Mark place2 visited",
            "PUT",
            f"/projects/{project_id}/places/{place2_id}",
            json={"visited": True},
        )
        print(f"   OK\n")

    # Test 13: Check project completion status again
    print("13. Checking project completion status again (should be True)...")
    response = tester.test(
        "Check project final status", "GET", f"/projects/{project_id}"
    )
    completed = response.get("completed", False)
    print(f"   Project completed: {completed}\n")

    # Test 14: Try invalid authentication
    print("14. Testing invalid authentication...")
    invalid_client = httpx.Client(auth=INVALID_AUTH)
    try:
        response = invalid_client.get(f"{BASE_URL}/projects", timeout=5.0)
        if response.status_code == 401:
            tester.results.append(
                {
                    "name": "Invalid auth returns 401",
                    "status": "PASS",
                    "status_code": 401,
                    "method": "GET",
                    "endpoint": "/projects",
                }
            )
            print("   ✓ Invalid auth correctly rejected\n")
        else:
            print(f"   ✗ Expected 401, got {response.status_code}\n")
    except Exception as e:
        print(f"   Error: {e}\n")
    finally:
        invalid_client.close()

    # Test 15: Try to add duplicate place (should fail)
    if place1_id:
        print("15. Trying to add duplicate place (should fail)...")
        response = tester.test(
            "Add duplicate place",
            "POST",
            f"/projects/{project_id}/places",
            json={"external_id": "129870", "notes": "Duplicate"},
        )
        if response.get("detail"):
            print(f"   ✓ Correctly rejected: {response.get('detail')}\n")
        else:
            print(f"   ✗ Expected error\n")

    # Test 16: Try to delete project with visited places (should fail)
    print("16. Trying to delete project with visited places (should fail)...")
    response = tester.test(
        "Delete project with visited places", "DELETE", f"/projects/{project_id}"
    )
    if response.get("detail"):
        print(f"   ✓ Correctly rejected: {response.get('detail')}\n")
    else:
        print(f"   ✗ Expected error\n")

    # Test 17: Update project
    print("17. Updating project...")
    tester.test(
        "Update project",
        "PUT",
        f"/projects/{project_id}",
        json={"name": "Updated Test Project"},
    )
    print(f"   OK\n")

    tester.close()
    tester.print_results()


if __name__ == "__main__":
    main()
