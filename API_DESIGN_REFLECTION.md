# API Design and Development

## 1. Client-Server Architecture Reflection
 - The client is the Swagger UI(`/docs`), automated `pytest` tests(`TestClient`). The server is the FastAPI backend running on Uvicorn `http//127.0.0.1:8000`. They communicate by HTTP sending JSON data in the request and response bodies.
 - The new client's HTTP requests to match my existing URLs and JSON fields would need to change if I swapped Swagger UI for a website or mobile app. That seems easy enough.
 - The client and server are more tightly coupled than they should be at the JSON field names, because if I renamed a field like fabric_count on the server the client's request will break if the names don't match.
## 2. Service Decomposition
 -The Backend:
 auth/(users.py, dependencies.py) checks the Bearer tokens and roles(member vs. admin).
 core/(config.py, exceptions.py,error_handlers.py)loads settings and formats error responses.
 routers/(patterns.py, floss.py) handles the HTTP routes and status codes.
 services/(pattern_service.py, floss_service.py) holds the business rules (duplicate checks and building the shopping list).
 schemas/(schemas.py, problem_details.py) validates the JSON inputs and error shapes.
 I drew the boundaries there because the HTTP routes can stay separate from the business rules. It makes the code easier to test and upgrade later.
 - The /patterns/fabric-calculator and /patterns/stitch-timer routes live inside app/main.py. They could move to a new routers/tools.py file so all routes stay in routers/, but keeping them in main.py makes sure they load before the /patterns/{pattern_id}.If fabic-calculator or stitch-timer didn't come first it could fail.
 - I divided it But I guess I could divide the patterns and floss even more if it got bigger.Divide it into its separate files.
## 3. State Management: Stateful vs. Stateless API Design
 - All of my API routes are stateless. The server doesn't need to keep login sessions because every request has its own Bearer token inside the Authorization header. Making it stateless helps keep the server independent and easy to test.
 - My system keeps state in Python dictionaries in memory(self._patterns and self._floss in services) and HEALTH_CHECK_COUNT in app/main.py. The tradeoff is that storing data in memory is fast and needs no database setup for demos, but everything resets if the server restarts.
## 4. REST API & Resource Design
 - My core resources are /patterns (and /patterns/{pattern_id}) and /floss(and /floss/{floss_id}).I also added /patterns/{pattern_id}/shopping-list. I chose this structure because its easy to read and shows how the shopping list connects to a specific pattern.
 - One resource I could redesign could be the pattern's colors list. Right now it only has names like "DMC 310", so I would change it to also include how much thread does the pattern uses.
 - My routes let the client add, view, edit, and delete patterns and floss(POST, GET, PUT, DELETE). The /patterns/{pattern_id}/shopping-list route helps the client by automatically comparing a pattern's colors against their leftover thread in one request instead of making the client compare two lists by hand.
 - My /floss route doesn't have a DELETE  endpoint. Instead of deleting a thread color when you run out, you update thread_owned to 0 so the DMC code and color name stay saved in your list for next time.
## 5. HTTP Methods, CRUD & Response Design
 - CRUD to HTTP method mapping:
  - Create --> POST (/patterns, /floss)
  - Read --> GET (/patterns, /patterns/{pattern_id}, /patterns/{pattern_id}/shopping-list, /floss, /floss/{floss_id}, /, /health)
  - Update --> PUT (/patterns/{pattern_id}, /floss/{floss_id})
  - Delete --> DELETE (/patterns/{pattern_id})
  - `/floss` has no `DELETE` route because leftover thread is updated to `0` using `PUT` instead of deleted.
 - Successful requests return the requested JSON data directly, while all errors go through app/core/error_handlers.py and return a consistent Problem Details JSON format explaining what went wrong.
 - POST /floss, returning a 409 error for duplicates keeps the client from overwriting saved thread counts and tells the user to use PUT instead.
## 6. API Specification & Documentation
 - My API is documented by FastAPI using OpenAPI(openapi.json) and Swagger UI(/docs), and is generated automatically from my code instead of being maintained in a separate file.
 - I like how organized my Swagger UI spec looks with all the routes grouped into sections. I think it makes the API easy to read.
 - Maybe one gap can be is the demo tokens (member and admin). You don't know which one to use.
## 7. Synchronous vs. Asynchronous API Design
- `POST /patterns` is synchronous because it reads and writes Python dictionaries right away. If I were to create a route that checks live thread prices online, it should be async because we would be waiting for another server and we wouldn't want it to go slow.
- If it were sync then we would wait a long time.
- I have everything synchronous. If I added a feature that generates pattern images from photos that would be async.
## 8. API Testing & Conformance
- My unit test is about testing services and schemas and my integration is about workflows. I did it because unit tests verify Python behavior by itself without making HTTP requests, while integration tests use TestClient to send HTTP requests through FastAPI and test multiple layers working together from start to finish.
- I verified conformance to my documented contract by the tests in Swagger so it can give correct feedback.
- One bug was the fabric calculator gave a 422 error instead of a 404. I changed it by moving the patterns.router to below the fabric calculator and stitch timer routes in app/main.py.
## 9. Real-World Grounding & Lessons Learned
- One concern is that it does not save because I didn't add PostgreSQL. Another thing I would add is I would give everyone their own account instead of admin member tokens.
- I would add PostgreSQL so there is permanent storage instead of resetting when the server restarts.
- I used AI to check syntax and generate code structure, and I understand without AI.