import csv
import sys


def main():
    # Check for command line arguments
    if len(sys.argv) != 3:
        print("Usage: python dna.py data.csv sequence.txt")
        sys.exit(1)

    # Read CSV file
    database = []
    strs = []
    with open(sys.argv[1]) as file:
        reader = csv.DictReader(file)
        strs = reader.fieldnames[1:]  # Get STR names (skip 'name')
        for row in reader:
            database.append(row)

    # Read DNA sequence
    with open(sys.argv[2]) as file:
        sequence = file.read().strip()

    # Find longest match counts for each STR
    counts = {}
    for str_name in strs:
        counts[str_name] = longest_match(sequence, str_name)

    # Check for matches
    for person in database:
        match = True
        for str_name in strs:
            if int(person[str_name]) != counts[str_name]:
                match = False
                break
        if match:
            print(person["name"])
            return

    print("No match")


def longest_match(sequence, subsequence):
    """
    Returns length of longest run of subsequence in sequence.
    """
    longest_run = 0
    subsequence_len = len(subsequence)
    sequence_len = len(sequence)

    for i in range(sequence_len):
        count = 0
        while True:
            start = i + count * subsequence_len
            end = start + subsequence_len
            if sequence[start:end] == subsequence:
                count += 1
            else:
                break
        longest_run = max(longest_run, count)

    return longest_run


if __name__ == "__main__":
    main()
