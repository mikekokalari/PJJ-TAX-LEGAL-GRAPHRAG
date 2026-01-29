import os
import sys
from pathlib import Path
from pjj_tax_legal.agent import Agent
from pjj_tax_legal.orchestrator.tax_workflow.searcher import TaxResponseSearcher

# Add the src directory to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), 'src')))

# Remove the problematic path
pjj_parallel_dev_path = 'C:\\Users\\Admin\\Desktop\\PJJ-Parallel-DEV\\src'
if pjj_parallel_dev_path in sys.path:
    sys.path.remove(pjj_parallel_dev_path)

def main():
    print("Python path:", sys.path)
    print("Starting refactor test...")
    try:
        # We need to initialize the Agent and TaxResponseSearcher
        # The Agent needs a memory_path, but it shouldn't be used by the new searcher.
        # We'll provide a dummy path.
        dummy_memory_path = Path("./dummy_memory")
        agent = Agent(memory_path=dummy_memory_path)
        searcher = TaxResponseSearcher(agent=agent, memory_path=dummy_memory_path)

        # Now, let's call the generate method
        print("Calling generate method...")
        result = searcher.generate(request="test query", categories=["CIT"])

        # Print the result
        print("Result:", result)

        if result.success:
            print("Test passed: generate method returned success.")
        else:
            print("Test failed: generate method returned failure.")
            if result.error:
                print("Error:", result.error)

    except Exception as e:
        print(f"An exception occurred: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
