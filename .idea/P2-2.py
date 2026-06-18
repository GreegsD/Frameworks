def sum_and_count_divisible(total_sum=0, count=0):
    num = int(input("Enter a number (0 to stop): "))
    if num == 0:
        return total_sum, count
    if num % 5 == 0:
        total_sum += num
        count += 1
    return sum_and_count_divisible(total_sum, count)


sum_result, count_result = sum_and_count_divisible()
print(f"Sum of numbers divisible by 5: {sum_result}")
print(f"Count of numbers divisible by 5: {count_result}")
