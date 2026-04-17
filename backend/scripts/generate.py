import sys
from pathlib import Path

# Add parent directory to Python path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from generation.chain import RAGChain

def main():
    rag = RAGChain()

    while True:
        query = input("\nAsk a question (or 'exit'): ")
        if query.lower() == "exit":
            break

        response = rag.run(query)
        print("\nAnswer:\n", response["answer"])
        print("\nSources:")
        for src in response["sources"]:
            print(src)


if __name__ == "__main__":
    main()
