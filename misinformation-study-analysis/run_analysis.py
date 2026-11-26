"""Execute a supplied study notebook in process and save its results beside it."""
import argparse
from pathlib import Path

import matplotlib
import nbformat
from IPython.core.interactiveshell import InteractiveShell
from IPython.utils.capture import capture_output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("analysis", choices=("behaviour", "survey"))
    args = parser.parse_args()
    source = Path(f"{args.analysis}_analysis.ipynb")
    target = Path(f"{args.analysis}-executed.ipynb")
    notebook = nbformat.read(source, as_version=4)
    matplotlib.use("Agg")
    shell = InteractiveShell.instance()
    executed = 0
    for index, cell in enumerate(notebook.cells, start=1):
        if cell.cell_type != "code":
            continue
        with capture_output() as captured:
            result = shell.run_cell(cell.source, store_history=True)
        failure = result.error_before_exec or result.error_in_exec
        if failure:
            raise RuntimeError(f"Cell {index} of {source} failed") from failure
        executed += 1
        cell.execution_count = result.execution_count
        cell.outputs = []
        for stream, value in (("stdout", captured.stdout), ("stderr", captured.stderr)):
            if value:
                cell.outputs.append(nbformat.v4.new_output("stream", name=stream, text=value))
        for output in captured.outputs:
            cell.outputs.append(nbformat.v4.new_output("display_data", data=output.data, metadata=output.metadata))
    nbformat.write(notebook, target)
    print(f"Executed {executed} {args.analysis} cells and saved {target}")


if __name__ == "__main__":
    main()
