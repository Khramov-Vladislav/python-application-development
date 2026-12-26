from rationalnumbersiterator import RationalNumbersIterator

def main() -> None:
    iter = RationalNumbersIterator()
    for i in range(100):
        print(next(iter))
if __name__ == "__main__":
    main()