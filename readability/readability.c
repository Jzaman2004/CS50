#include <cs50.h>
#include <ctype.h>
#include <math.h>
#include <stdio.h>
#include <string.h>

int main(void)
{
    // Get input text from user
    string text = get_string("Text: ");

    // Count letters, words, and sentences
    int letters = 0;
    int words = 1;
    int sentences = 0;

    for (int i = 0, len = strlen(text); i < len; i++)
    {
        char c = text[i];

        // Count letters
        if (isalpha(c))
        {
            letters++;
        }
        // Count words (spaces separate words)
        else if (c == ' ')
        {
            words++;
        }
        // Count sentences
        else if (c == '.' || c == '!' || c == '?')
        {
            sentences++;
        }
    }

    // Calculate average letters per 100 words
    float L = (letters / (float) words) * 100;

    // Calculate average sentences per 100 words
    float S = (sentences / (float) words) * 100;

    // Calculate Coleman-Liau index
    float index = 0.0588 * L - 0.296 * S - 15.8;

    // Round to nearest integer
    int grade = round(index);

    // Output grade
    if (grade < 1)
    {
        printf("Before Grade 1\n");
    }
    else if (grade >= 16)
    {
        printf("Grade 16+\n");
    }
    else
    {
        printf("Grade %d\n", grade);
    }
}
