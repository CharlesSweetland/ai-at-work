Happy to. "Duplicate customer" can mean a few different things, so I'd like to settle some points before I write anything. Here's round one. Each question has my recommended answer; just say "agree" or correct the ones that are wrong.

1. **Language and where it runs.** What language should this be in, and where will it run: a one-off script, part of an existing app, or a scheduled job?
   *Recommended:* Python, as a standalone function you can call from a script or import into your app.

2. **Where the customer list lives and what it looks like.** Is it a CSV or Excel export, a database table, an API response, or a list already in memory? What are the columns (for example ID, name, email, phone, address, created date)?
   *Recommended:* A CSV export with a unique customer ID plus name, email, phone and address columns. Please paste the header row or a few anonymised sample rows if you can.

3. **Roughly how big is it?** Hundreds, tens of thousands, or millions of rows?
   *Recommended:* Under 100,000 rows. That fits comfortably in memory and lets us skip anything clever for performance.

4. **What makes two rows "the same customer"?**
   - (a) Rows that are identical in every column
   - (b) Rows that match on one key field, such as email
   - (c) Rows that match on a combination of fields, such as name plus postcode
   - (d) Rows that are probably the same person despite typos or formatting differences ("Jon Smith" and "John Smith", same phone number)

   *Recommended:* (b), matching on email after light clean-up. It catches most real duplicates without the false-merge risk that comes with fuzzy matching. Tell me if you know your duplicates come in with different emails.

5. **What should happen to a duplicate group?** Keep one row and drop the others, or merge them into one row that combines the best information from each (one row has the phone number, another has the address)?
   *Recommended:* Keep one row and drop the rest for a first version. Merging is more useful but needs rules for every field.

6. **Is this destructive or reviewable?** Should the function just return the cleaned list, or should it also produce a report of what it removed, so someone can check before the original data is changed?
   *Recommended:* Return the cleaned list plus a separate list of removed rows, each tagged with the ID of the row it was a duplicate of. Nothing is deleted from the source system automatically.

Once I have these, I'll follow up on how matching values get cleaned up and which record wins in each group.
