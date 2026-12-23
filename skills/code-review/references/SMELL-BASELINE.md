# Fowler Code Smell Baseline

Use this fixed set of smells from Fowler's *Refactoring*, chapter 3, in every Standards review, including reviews of repositories with no documented standards.

Treat each smell as a heuristic. Name the suspected smell, cite the affected code, and explain its concrete cost. If an applicable documented standard endorses the pattern, suppress the smell finding. Skip a finding covered by automation only when there is evidence of enforcement on the reviewed scope.

Favor simple interfaces and recommend a change only when it improves the code within the agreed scope. Similar-looking code alone does not justify a shared abstraction.

| Smell | What to investigate | Suggested remedy |
|---|---|---|
| **Mysterious Name** | A function, variable, or type has a name that hides what it does or holds. | Rename it. If no clear name fits, examine whether the design has a clear responsibility. |
| **Duplicated Code** | The same logic appears in multiple places. | Extract it when the copies serve the same responsibility and a shared abstraction improves the design. |
| **Feature Envy** | A method reaches into another object's data more than its own. | Consider moving the method to the object whose data it uses. |
| **Data Clumps** | The same fields or parameters keep traveling together. | Group them into one type when that improves clarity. |
| **Primitive Obsession** | A primitive value or string represents a domain concept that needs its own type. | Introduce a small domain type when justified. |
| **Repeated Switches** | The same conditional dispatch on a type recurs across the change. | Consider polymorphism or a shared map when it simplifies the design. |
| **Shotgun Surgery** | One logical change requires edits scattered across many files. | Gather the pieces that change together into one module. |
| **Divergent Change** | One file or module changes for several unrelated reasons. | Split responsibilities so each part has a clear reason to change. |
| **Speculative Generality** | Abstractions, parameters, or hooks serve needs the current scope does not have. | Remove or inline them until a concrete need appears. |
| **Message Chains** | A caller follows a long chain of objects and depends on their internal structure. | Hide the navigation behind an appropriate interface. |
| **Middle Man** | A class or function mostly delegates without providing meaningful value. | Remove the indirection when it serves no useful purpose. |
| **Refused Bequest** | A subclass or implementer ignores or overrides most of what it inherits. | Consider composition in place of inheritance. |
