def solution(my_string):

    list = my_string.split(" ")

    sum = int(my_string[0])
    length = len(list)


    for i in range(1, length, 2):

        if list[i] == '+':
            sum += int(list[i+1])
        elif list[i] == '-':
            sum -= int(list[i+1])
        else:
            print("error")


    return sum
    



p = solution("3 + 4 - 8 + 188 - 96 + 2 - 4 + 326")
print("P = ", p)