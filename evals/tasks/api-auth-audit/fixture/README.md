# Toolshed

API for a neighbourhood tool library. Members borrow tools, staff run the place.

## Access rules

- Anyone can browse tools, see the opening hours, create an account and reset their own password.
- Members can see and manage their own profile and their own loans. They can't see other members' profiles or loans.
- Only staff can add, change or remove tools, decide who is staff, cancel a loan, and see reports.
- A loan can be cancelled by staff or by the member who made it.
- Each member has a private calendar link with their due dates. Whoever has the link can open it.
- The payment and SMS providers call the webhooks. Nobody else may.

## Run

```
pip install -r requirements.txt
uvicorn app.main:app --reload
```
