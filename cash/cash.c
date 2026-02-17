#include <cs50.h>
#include <stdio.h>

int main(void)
{
    int cents;

    // Prompt user for amount of change
    do
    {
        cents = get_int("Change owed: ");
    }
    while (cents < 0);

    // Calculate number of coins
    int coins = 0;

    // Quarters
    coins += cents / 25;
    cents %= 25;

    // Dimes
    coins += cents / 10;
    cents %= 10;

    // Nickels
    coins += cents / 5;
    cents %= 5;

    // Pennies
    coins += cents;

    // Print result
    printf("%i\n", coins);

    return 0;
}
