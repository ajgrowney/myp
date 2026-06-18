"""
Read in the first 8 bytes of a file

"""
import sys

if __name__ == "__main__":
    filename = sys.argv[1]

    with open(filename, "rb") as f:
        data = f.read(8)
        input("Press enter to continue...")
        print(type(data))
        print(data)
        print(sys.getsizeof(data))

    with open(filename, "r") as f:
        data = f.read(8)
        print(type(data))
        print(data)
        print(sys.getsizeof(data))
