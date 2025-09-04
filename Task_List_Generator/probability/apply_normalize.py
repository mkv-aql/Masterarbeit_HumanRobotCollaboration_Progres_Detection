__author__ = 'mkv-aql'

# list = [1,2,3,4,5,6,7,8,9,10]
# list_2 = [['action_1', 1],['action_2', 3],['action_3', 5],['action_4', 7],['action_5', 9]]

# print shape of list
# print(len(list))
# print(len(list_2))


# normalize the list
def normalize_list(list):
    """
    Takes a list: [['action_1', 1],['action_2', 3]]
    Returns a normalized list: [['action_1', 0.25],['action_2', 0.75]]
    """
    sum = 0
    for i, j in list:
        sum += j
    for i in range(len(list)):
        list[i][1] = list[i][1] / sum
        # limit to 2 decimal places
        list[i][1] = round(list[i][1], 2)
    return list


# print(normalize_list(list_2))