#include <cs50.h>
#include <ctype.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// Function to check if string contains only digits
bool only_digits(string s);

// Function to rotate a character
char rotate(char c, int key);

int main(int argc, string argv[])
{
    // Check command line arguments
    if (argc != 2)
    {
        printf("Usage: ./caesar key\n");
        return 1;
    }

    // Check if argument contains only digits
    if (!only_digits(argv[1]))
    {
        printf("Usage: ./caesar key\n");
        return 1;
    }

    // Convert key to integer
    int key = atoi(argv[1]);

    // Get plaintext from user
    string plaintext = get_string("plaintext:  ");

    // Output ciphertext
    printf("ciphertext: ");
    for (int i = 0, len = strlen(plaintext); i < len; i++)
    {
        printf("%c", rotate(plaintext[i], key));
    }
    printf("\n");

    return 0;
}

// Check if string contains only digits
bool only_digits(string s)
{
    for (int i = 0, len = strlen(s); i < len; i++)
    {
        if (!isdigit(s[i]))
        {
            return false;
        }
    }
    return true;
}

// Rotate a character by key positions
char rotate(char c, int key)
{
    // Check if character is lowercase letter
    if (islower(c))
    {
        return 'a' + (c - 'a' + key) % 26;
    }
    // Check if character is uppercase letter
    else if (isupper(c))
    {
        return 'A' + (c - 'A' + key) % 26;
    }
    // Return non-alphabetic characters unchanged
    else
    {
        return c;
    }
}
