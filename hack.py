import sys
import socket
import itertools
import json
from time import time

class SiteTester:
    def __init__(self, ip_address, port):
        self.ip_address = ip_address
        self.port = port
        # creating the socket
        self.client_socket = socket.socket()

        # Connect to a host and a port using the socket.
        self.address = (ip_address, port)
        self.client_socket.connect(self.address)

    def refresh_connection(self):
        self.client_socket.close()
        self.client_socket = socket.socket()
        self.client_socket.connect(self.address)

    def test_login_password_pair(self, login_to_test, password_to_test):
        # converting to json
        json_data_send = self.convert_to_json(login_to_test, password_to_test)

        # converting to bytes
        # print(password_to_test)
        data = json_data_send.encode()
        # sending through socket
        self.client_socket.send(data)
        # Receive the server’s response.
        response = self.client_socket.recv(1024)
        # decoding from bytes to string
        json_response_decoded = response.decode()
        # decoding from json to dictionary
        dict_response = self.convert_to_dict_from_json(json_response_decoded)
        # print(dict_response)
        return dict_response['result']

        '''If the password is correct, you will receive the Connection success! message 
                from the server. Otherwise, you will receive the Wrong password! message. 
                The server itself cannot receive more than a million attempts, 
                so if your program works indefinitely, you will see the unfortunate message 
                Too many attempts.'''

    def convert_to_json(self, login, password):
        return json.dumps({"login": login, "password": password})

    def convert_to_dict_from_json(self, json_data):
        return json.loads(json_data)


class PasswordFromLetterGenerator:  # stage 2 not used in stage 4
    def __init__(self):
        self.password_symbols = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789'
        self.letter_iterator = iter(self.password_symbols)
        self.good_start_of_password = ''

    def reset_iterator(self):
        self.letter_iterator = iter(self.password_symbols)

    def next(self):
        try:
            next_letter = next(self.letter_iterator)
            return self.good_start_of_password + next_letter
        except StopIteration:
            self.reset_iterator()
            print('password not found!')
            quit()

class DictBasedWordGenerator:  # used in stage 4
    def __init__(self, word_list):
        self.index = 0
        self.passwords = word_list
        self.input_for_variants_iterator = None
        self.password_from_dict_to_check = None
        self.password_from_dict_iterator = iter(self.passwords)
        self.my_password_variants_iterator = None
        self.refresh_password_iterator()

    def refresh_password_iterator(self):
        self.password_from_dict_to_check = next(self.password_from_dict_iterator)
        # print(self.password_from_dict_to_check)
        list_for_iterator = list(
            zip([*self.password_from_dict_to_check.lower()], [*self.password_from_dict_to_check.upper()]))
        list_for_iterator_verified = []
        for position in list_for_iterator:
            if position[0] == position[1]:
                list_for_iterator_verified.append(position[0])
            else:
                list_for_iterator_verified.append(position)
        self.input_for_variants_iterator = list_for_iterator_verified
        # print(self.input_for_variants_iterator)
        self.my_password_variants_iterator = itertools.product(*self.input_for_variants_iterator)

    def next(self):
        try:
            next_password = next(self.my_password_variants_iterator)
            self.index += 1
            return next_password
        except StopIteration:
            self.index += 1
            self.refresh_password_iterator()
            return next(self.my_password_variants_iterator)


def main():
    args = sys.argv  # we get the list of arguments from command line
    # print('Arguments:', args)
    parameters = {'ip_address': args[1], 'port': int(args[2])}
    # print(parameters)
    my_hacker = SiteTester(parameters['ip_address'], parameters['port'])
    with open('C:\\Users\\krysn\\PycharmProjects\\Password Hacker with Python\\Password Hacker with Python\\task\\hacking\\logins.txt') as file:
        logins_list = file.read().split('\n')
    my_password_generator = PasswordFromLetterGenerator()
    my_login_generator = DictBasedWordGenerator(logins_list)

    # finding login
    maximum_response_time = 0
    minimum_response_time = 1
    while True:
        next_login = ''.join(my_login_generator.next())

        # measuring time
        start = time()
        test_result = my_hacker.test_login_password_pair(next_login, 'password')
        end = time()
        response_time = end - start

        minimum_response_time = min(minimum_response_time, response_time)
        maximum_response_time = max(maximum_response_time, response_time)
        if test_result == "Wrong login!":
            continue
        elif test_result == "Wrong password!":
            true_login = next_login
            break
        else:
            print(test_result + "login searching phase")
            quit()

    # finding password


    while True:
        next_password = ''.join(my_password_generator.next())

        # measuring time
        start = time()
        test_result = my_hacker.test_login_password_pair(true_login, next_password)
        end = time()
        response_time = end - start
        if response_time > maximum_response_time:
            my_password_generator.good_start_of_password = next_password
            my_password_generator.reset_iterator()
            continue
        elif test_result == "Wrong password!":
            continue
        elif test_result == "Exception happened during login":
            my_password_generator.good_start_of_password = next_password
            my_password_generator.reset_iterator()
            continue
        elif test_result == "Connection success!":
            true_password = next_password
            break

    output_json = json.dumps({"login": true_login, "password": true_password})

    print(output_json)


if __name__ == '__main__':
    main()
