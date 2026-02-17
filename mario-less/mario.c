#include <cs50.h>
#include <stdio.h>

int main(void)
{
    int height;

    // Prompt user for height (must be greater than 0)
    do
    {
        height = get_int("Height: ");
    }
    while (height < 1);

    // Print the pyramid
    for (int i = 1; i <= height; i++)
    {
        // Print spaces
        for (int j = 0; j < height - i; j++)
        {
            printf(" ");
        }

        // Print hashes
        for (int j = 0; j < i; j++)
        {
            printf("#");
        }

        // Move to next line
        printf("\n");
    }
}
