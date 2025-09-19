<!-- List the design decisions here -->

The following design guidelines apply to all aspects of the project:

* **IMPORTANT**: You will *NOT* write any code to any file or commit any file to git without permission. Do so only after the architect approves your suggested changes.
* You will implement the project in small batches - do not generate code in one-shot. Generate a little code, ask for approval from the architect, and then proceed to write the code to file and do git commit etc.
* You will generate code in *Python* for this project. All code must be run only in a Python virtual environment. Freeze all package dependencies into a `requirements.txt` file.
* Generate idiomatic Python code favored by the Python community. Be concise and choose simplicity over technical superiority. Make the code 'Pythonic' as much as possible.
* Generate unit tests for all public methods and get maximum coverage as much as possible.
* Use asynchronous and/or multi-threading where possible in the indexing code to speed up indexing. The query code can be single-threaded.
* Use as many CPU cores as possible. Memory consumption can be high because the system has a lot of RAM.
* Avoid ORMs, and write straight SQL code to talk to sqlite.
* Avoid dependencies if the solution can be solved using the Python standard library. Use external packages only if there is a performance advantage, or if the code can be cleaner and 'Pythonic'.
* Make effective use of Git to evolve the code stage by stage. You will implement features in small batches with the assistance of the architect.
* Avoid creating classes and using inheritance. Just create functions and then compose them. Use a functional, immutable approach to code. Use of `itertools` and `functools` from the Python standard library is highly encouraged.
* Avoid static typing and type annotation. Keep the code simple and follow the Pythonic approach of dynamic typing
* Do not make files too big. Keep functions small. Split code into multiple smaller files.
* Separate out the CLI from the core library used for indexing and querying. The CLI is a thin wrapper around the core library.
* Avoid over-commenting the code
* Avoid too many println and debug statements. Do not add fancy unicode symbols in the output. Keep the output in simple plain text in tabular format.
