def fibonacci(n):
    """Return a list of Fibonacci numbers up to the nth term."""
    if n <= 0:
        return []
    elif n == 1:
        return [0]
    sequence = [0, 1]
    for i in range(2, n):
        sequence.append(sequence[-1] + sequence[-2])
    return sequence

if __name__ == '__main__':
    try:
        n = int(input('Enter the number of Fibonacci terms to generate: '))
        result = fibonacci(n)
        print(f'Fibonacci sequence ({n} terms): {result}')
    except ValueError:
        print('Please enter a valid integer.')
