---
name: filling-ms-forms
description: Opens and fills an extra Microsoft Form that a job posting requires (interest forms, availability forms), using the user's profile answers, and submits only after approval. Use when a posting or tracker note has a forms.office.com or forms.cloud.microsoft link, or the user asks to fill a form.
---

# Filling Microsoft Forms

## Steps
- [ ] 1. Open the form in a new tab of the automation Chrome. If it asks to sign in, check whether the session is already signed in first; only then ask the user
- [ ] 2. Read every question. Answer from `profile/applicant_profile.md` and `profile/profile.json`
- [ ] 3. Unknown answer → ask with buttons ("Q n of N"), save the answer to the profile
- [ ] 4. Attach files the form asks for (certificates in `resumes/ATTACHMENTS/`, the tailored PDF)
- [ ] 5. Ask for approval with the form's link, then submit
- [ ] 6. Confirm "Your response was submitted", note it in the tracker row, close the tab

## Selectors
- Text fields: `[data-automation-id=textInput]`, in page order; containers are questionItem
- Choices: `input[value^="..."]` (values often have trailing spaces)
- File input accepts up to 3 files
- Titles can contain non-breaking spaces (\xa0); normalize before matching
- Answering "Yes" can reveal new branching questions; re-read the page after each choice
