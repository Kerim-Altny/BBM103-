import locale
from sys import argv
import string

locale.setlocale(locale.LC_ALL, 'en_US.UTF-8')

#----------------------------------FUNCTIONS-----------------------------------------#

def sentence_count(text):
    """2.2 - Count sentences in text with counting '.' '!' '?' '...'"""
    punctations = [".", "!", "?"]
    total_sentences = 0
    #Count sentence-ending punctations
    for punct in punctations:
        total_sentences += text.count(punct)
    total_sentences -= text.count("...") * 2 #Its normally count 3 sentences with ending "."
    return total_sentences

def words_char_count(clean_text):
    """2.5 - Count  characters in text excluding punctuation and whitespace.
       Only characters in the words"""
    total_chars = 0
    for word in clean_text.split():
        if word.endswith("'"): #like " arms' "
            word = word[:-1]
        for char in word:
            if char.isalnum() or char == "-" or char == "'": #Count only alphabetic characters with punct inside word
                total_chars += 1
    return total_chars

def shortest_words(words):
    """ 2.6 - Find the shortest word.
       If there are many shortest words, return all"""
    shortest_word_list = []
    shortest_word = min(words, key=len)
    shortest_word_list.append(shortest_word)
    # Add all words with the same length as the shortest word
    for word in words:
        if len(word) == len(shortest_word):
            if word not in shortest_word_list:
                shortest_word_list.append(word)
    return shortest_word_list

def longest_words(words):
    """ 2.6 - Find the longest word.
       If there are many longest words, return all"""
    longest_word_list = []
    longest_word = max(words, key=len)
    longest_word_list.append(longest_word)
    # Add all words with the same length as the longest word
    for word in words:
        if len(word) == len(longest_word):
            if word not in longest_word_list:
                longest_word_list.append(word)
    return longest_word_list

def frequency(clean_text):
    """2.7 - Calculate frequency of all words in text.
        Words are then sorted by frequency (descending) and alphabetically (ascending) in case of ties."""
    unique_words = []
    frequencies = {}
    # Split the clean text into words and add them to the unique_words list
    for word in clean_text.split():
        if word.endswith("'") or word.endswith("."): #like " arms' "
            word = word[:-1]
        unique_words.append(word)
    for word in unique_words:
        if word not in frequencies:
            frequency_of_word = unique_words.count(word) / len(unique_words)
            frequencies[word] = frequency_of_word
    #Sort the frequencies.Primary by frequency (descending), secondary by word (alphabetically ascending)
    sorted_frequencies = dict(sorted(frequencies.items(), key=lambda x: (-x[1], x[0])))
    return sorted_frequencies

#-------------------------------------------INPUTS-----------------------------------------#

def main():
    with open(argv[1],'r') as input_file:
        text = input_file.read().lower()
        clean_text=text
        words=text.split()
        for punct in string.punctuation:
            if punct != "-" and punct != "'":
                clean_text=clean_text.replace(punct,"")

    #Statistics Assignments

    total_words = len(text.split())       #2.1-Number of words in text.(white-space)
    total_sentences = sentence_count(text) #2.2
    if total_sentences > 0:
        average_word=total_words/total_sentences      #2.3-Average words per sentences
    else:
        average_word=0
    total_characters = len(text)        #2.4-Number of characters in text(everything)
    total_characters_in_words = words_char_count(clean_text) #2.5
    shortest_words_list = shortest_words(words) #2.6
    longest_words_list = longest_words(words) #2.6
    sorted_frequencies = frequency(clean_text) #2.7

#-------------------------------------------OUTPUTS-----------------------------------------#

    with open(argv[2],'w') as output_file:
        output_file.write("Statistics about {:7}:\n".format(argv[1])) #File Name
        output_file.write("{:24}: {}\n".format("#Words",total_words)) #2.1
        output_file.write("{:24}: {}\n".format("#Sentences",total_sentences)) #2.2
        output_file.write("{:24}: {:.2f}\n".format("#Words/#Sentences",average_word)) #2.3
        output_file.write("{:24}: {}\n".format("#Characters",total_characters)) #2.4
        output_file.write("{:24}: {}\n".format("#Characters (Just Words)",total_characters_in_words)) #2.5

        if len(shortest_words_list)==1: #2.6 Shortest
            shortest_word=shortest_words_list[0]
            print(shortest_word)
            output_file.write("{:24}: {:<24} ({:.4f})\n".format("The Shortest Word", shortest_word,sorted_frequencies[shortest_word]))
        else:
            output_file.write("{:24}:\n".format("The Shortest Words"))
            for i in sorted(shortest_words_list):
                output_file.write("{:24} ({:.4f})\n".format(i,sorted_frequencies[i]))

        if len(longest_words_list)==1: #2.6 Longest
            longest_word=longest_words_list[0]
            output_file.write("{:24}: {:<24} ({:.4f})\n".format("The Longest Word", longest_word,sorted_frequencies[longest_word]))
        else:
            output_file.write("{:24}:\n".format("The Longest Words"))
            for i in sorted(longest_words_list):
                output_file.write("{:24} ({:.4f})\n".format(i,sorted_frequencies[i]))

        output_file.write("{:24}:\n".format("Words and Frequencies")) #2.7 Frequencies
        for word in sorted_frequencies:
            if word== list(sorted_frequencies.keys())[-1]: #for last empty line
                output_file.write(f"{word:<24}: {sorted_frequencies[word]:.4f}")
            else:
                output_file.write(f"{word:<24}: {sorted_frequencies[word]:.4f}\n")

#------------------------------------------------------------------------------------------#
if __name__ == '__main__':
    main()