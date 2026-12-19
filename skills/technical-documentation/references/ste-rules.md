# Writing rules (Simplified Technical English subset)

This is a SUBSET of Simplified Technical English principles. The official ASD-STE100 Issue 9 was not available and was not read (D-64). The validator `<platform>/scripts/validate-docs.sh` checks only the rules marked [auto]. Full rule text and banned word list: `<platform>/standards/documentation.md` and the glossary.

## Sentences
1. [auto] Procedure sentence: at most 20 words. Other sentence: at most 25 words.
2. One instruction per sentence. One topic per paragraph.
3. Use the active voice and the present tense. Use the imperative in steps ("Run the command.").
4. [auto] No contractions ("do not", not "don't").
5. [auto] Do not use the banned verbs and words listed in the standard.
6. Use the same word for the same thing. [auto] Use terms from `docs/glossary.md` only; the glossary `_Avoid_` column lists rejected terms.
7. Do not use idioms, jokes or marketing text.

## Structure
1. [auto] Put warnings and cautions before the step they apply to.
2. [auto] Put `Prerequisites:` before a procedure.
3. [auto] Number the steps of a procedure. One action per step.
4. Show command text in code blocks. Show file names, variables and values in `code` style.
5. State the expected result after a step that can fail.

## Content
1. Give facts you checked in code or config. Mark unknown facts `TODO`.
2. Never write secret values. Write variable names.
3. Link to the owner document for a topic owned elsewhere (see `ownership-matrix.md`).
