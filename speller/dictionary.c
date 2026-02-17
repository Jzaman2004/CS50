#include <ctype.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "dictionary.h"

// Represents a node in a hash table
typedef struct node
{
    char word[LENGTH + 1];
    struct node *next;
}
node;

// Choose number of buckets (higher number = fewer collisions but more memory)
const unsigned int N = 26 * 26;

// Hash table
node *table[N];

// Size of dictionary
unsigned int dict_size = 0;

// Hash function - use first two letters for better distribution
unsigned int hash(const char *word)
{
    // Convert first letter to lowercase
    unsigned int hash_value = tolower(word[0]) - 'a';

    // If there's a second letter, incorporate it
    if (word[1])
    {
        hash_value = hash_value * 26 + (tolower(word[1]) - 'a');
    }

    return hash_value % N;
}

// Load dictionary from file into memory
bool load(const char *dictionary)
{
    // Open dictionary file
    FILE *file = fopen(dictionary, "r");
    if (file == NULL)
    {
        return false;
    }

    // Buffer for a word
    char word[LENGTH + 1];

    // Insert words into hash table
    while (fscanf(file, "%s", word) != EOF)
    {
        // Allocate memory for new node
        node *n = malloc(sizeof(node));
        if (n == NULL)
        {
            fclose(file);
            return false;
        }

        // Copy word into node
        strcpy(n->word, word);

        // Hash word to get index
        unsigned int index = hash(word);

        // Insert node at beginning of list
        n->next = table[index];
        table[index] = n;

        // Increment dictionary size
        dict_size++;
    }

    // Close file
    fclose(file);

    return true;
}

// Returns number of words in dictionary if loaded, else 0 if not yet loaded
unsigned int size(void)
{
    return dict_size;
}

// Returns true if word is in dictionary, else false
bool check(const char *word)
{
    // Hash the word
    unsigned int index = hash(word);

    // Create lowercase version of word for comparison
    char lower_word[LENGTH + 1];
    strcpy(lower_word, word);
    for (int i = 0; lower_word[i]; i++)
    {
        lower_word[i] = tolower(lower_word[i]);
    }

    // Search through linked list for word
    for (node *cursor = table[index]; cursor != NULL; cursor = cursor->next)
    {
        if (strcmp(cursor->word, lower_word) == 0)
        {
            return true;
        }
    }

    return false;
}

// Unloads dictionary from memory
bool unload(void)
{
    // Iterate through each bucket
    for (int i = 0; i < N; i++)
    {
        // Free all nodes in linked list
        node *cursor = table[i];
        while (cursor != NULL)
        {
            node *temp = cursor;
            cursor = cursor->next;
            free(temp);
        }
        table[i] = NULL;
    }

    return true;
}
