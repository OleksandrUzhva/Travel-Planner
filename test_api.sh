API_URL="http://localhost:8000"
AUTH="admin:admin_password_123"

echo "=== Travel Planner API Test Suite ==="
echo ""

# Health check
echo "1. Health check"
curl -s "${API_URL}/" | jq .
echo ""
echo ""

# Create a project
echo "2. Create a project"
PROJECT_RESPONSE=$(curl -s -X POST "${API_URL}/projects" \
  -H "Content-Type: application/json" \
  -u "${AUTH}" \
  -d '{
    "name": "Чикаго 2024",
    "description": "Тур по музеям Чикаго",
    "start_date": "2024-07-01T00:00:00"
  }')

PROJECT_ID=$(echo "${PROJECT_RESPONSE}" | jq '.id')
echo "Created project with ID: ${PROJECT_ID}"
echo "${PROJECT_RESPONSE}" | jq .
echo ""
echo ""

# List all projects
echo "3. List all projects (paginated)"
curl -s -X GET "${API_URL}/projects?limit=10&offset=0" \
  -u "${AUTH}" | jq .
echo ""
echo ""

# Get single project
echo "4. Get single project (ID: ${PROJECT_ID})"
curl -s -X GET "${API_URL}/projects/${PROJECT_ID}" \
  -u "${AUTH}" | jq .
echo ""
echo ""

# Add a place to project
echo "5. Add first place (external_id: 129870)"
PLACE1_RESPONSE=$(curl -s -X POST "${API_URL}/projects/${PROJECT_ID}/places" \
  -H "Content-Type: application/json" \
  -u "${AUTH}" \
  -d '{
    "external_id": "129870",
    "notes": "Знаменитая работа",
    "visited": false
  }')

PLACE1_ID=$(echo "${PLACE1_RESPONSE}" | jq '.id')
echo "Created place with ID: ${PLACE1_ID}"
echo "${PLACE1_RESPONSE}" | jq .
echo ""
echo ""

# Add another place
echo "6. Add second place (external_id: 106819)"
PLACE2_RESPONSE=$(curl -s -X POST "${API_URL}/projects/${PROJECT_ID}/places" \
  -H "Content-Type: application/json" \
  -u "${AUTH}" \
  -d '{
    "external_id": "106819",
    "notes": "Шедевр импрессионизма",
    "visited": false
  }')

PLACE2_ID=$(echo "${PLACE2_RESPONSE}" | jq '.id')
echo "Created place with ID: ${PLACE2_ID}"
echo "${PLACE2_RESPONSE}" | jq .
echo ""
echo ""

# List places in project
echo "7. List all places in project"
curl -s -X GET "${API_URL}/projects/${PROJECT_ID}/places?limit=10&offset=0" \
  -u "${AUTH}" | jq .
echo ""
echo ""

# Get single place
echo "8. Get single place (place_id: ${PLACE1_ID})"
curl -s -X GET "${API_URL}/projects/${PROJECT_ID}/places/${PLACE1_ID}" \
  -u "${AUTH}" | jq .
echo ""
echo ""

# Update place - add notes
echo "9. Update place - add notes"
curl -s -X PUT "${API_URL}/projects/${PROJECT_ID}/places/${PLACE1_ID}" \
  -H "Content-Type: application/json" \
  -u "${AUTH}" \
  -d '{
    "notes": "Очень понравилось! Обновленные заметки"
  }' | jq .
echo ""
echo ""

# Mark place as visited
echo "10. Mark first place as visited"
curl -s -X PUT "${API_URL}/projects/${PROJECT_ID}/places/${PLACE1_ID}" \
  -H "Content-Type: application/json" \
  -u "${AUTH}" \
  -d '{
    "visited": true
  }' | jq .
echo ""
echo ""

# Check project status
echo "11. Check project status (should not be completed yet)"
curl -s -X GET "${API_URL}/projects/${PROJECT_ID}" \
  -u "${AUTH}" | jq '.completed'
echo ""
echo ""

# Mark second place as visited
echo "12. Mark second place as visited"
curl -s -X PUT "${API_URL}/projects/${PROJECT_ID}/places/${PLACE2_ID}" \
  -H "Content-Type: application/json" \
  -u "${AUTH}" \
  -d '{
    "visited": true
  }' | jq .
echo ""
echo ""

# Check project status again
echo "13. Check project status (should be completed now)"
curl -s -X GET "${API_URL}/projects/${PROJECT_ID}" \
  -u "${AUTH}" | jq '.completed'
echo ""
echo ""

# Try to delete place
echo "14. Delete second place"
curl -s -w "Status: %{http_code}\n" -X DELETE "${API_URL}/projects/${PROJECT_ID}/places/${PLACE2_ID}" \
  -u "${AUTH}"
echo ""
echo ""

# Try to delete project with visited places (should fail)
echo "15. Try to delete project with visited places (should fail)"
curl -s -X DELETE "${API_URL}/projects/${PROJECT_ID}" \
  -u "${AUTH}" | jq .
echo ""
echo ""

# Update project
echo "16. Update project"
curl -s -X PUT "${API_URL}/projects/${PROJECT_ID}" \
  -H "Content-Type: application/json" \
  -u "${AUTH}" \
  -d '{
    "name": "Чикаго 2024 - Обновлено",
    "description": "Полный тур по всем музеям"
  }' | jq .
echo ""
echo ""

# Test authentication failure
echo "17. Test with wrong credentials (should fail)"
curl -s -X GET "${API_URL}/projects" \
  -u "wrong:credentials" | jq .
echo ""
echo ""

echo "=== Tests completed ==="
