# Final submission checklist

- [ ] Confirm app runs locally with `streamlit run app.py`.
- [ ] Add `GROQ_API_KEY` to Streamlit Secrets; never commit the key.
- [ ] Test CSV upload, missing columns, invalid values and empty data.
- [ ] Verify all four segments and zero-order customers.
- [ ] Verify each generated persona has exactly two offers and SMS <=160 characters.
- [ ] Confirm only aggregate segment metrics are sent to Groq.
- [ ] Update `test-log.md` with actual observed results.
- [ ] Deploy and test the public Streamlit app.
