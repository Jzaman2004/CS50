#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

// Define a person with alleles
typedef struct person
{
    char alleles[2];
    struct person *parents[2];
}
person;

// Function prototypes
person *create_family(int generations);
void print_family(person *p, int generation);
void free_family(person *p);
char random_allele(void);

int main(void)
{
    // Seed random number generator
    srand(time(0));

    // Create a family with three generations
    person *p = create_family(3);

    // Print family
    print_family(p, 0);

    // Free memory
    free_family(p);
}

// Create a family with `generations`
person *create_family(int generations)
{
    // Allocate memory for new person
    person *p = malloc(sizeof(person));
    if (p == NULL)
    {
        return NULL;
    }

    // If we've reached the last generation
    if (generations == 1)
    {
        // Set parent pointers to NULL
        p->parents[0] = NULL;
        p->parents[1] = NULL;

        // Randomly assign alleles
        p->alleles[0] = random_allele();
        p->alleles[1] = random_allele();

        return p;
    }

    // Otherwise, recursively create the older generations
    else
    {
        // Create both parents
        p->parents[0] = create_family(generations - 1);
        p->parents[1] = create_family(generations - 1);

        // Randomly choose one allele from each parent
        p->alleles[0] = p->parents[0]->alleles[rand() % 2];
        p->alleles[1] = p->parents[1]->alleles[rand() % 2];

        return p;
    }
}

// Free `p` and all ancestors of `p`.
void free_family(person *p)
{
    // Base case
    if (p == NULL)
    {
        return;
    }

    // Free both parents
    free_family(p->parents[0]);
    free_family(p->parents[1]);

    // Free the person
    free(p);
}

// Print each family member and their alleles.
void print_family(person *p, int generation)
{
    // Base case
    if (p == NULL)
    {
        return;
    }

    // Print indentation
    for (int i = 0; i < generation; i++)
    {
        printf("    ");
    }

    // Print person
    if (generation == 0)
    {
        printf("Child (Generation %d): blood type %c%c\n", generation, p->alleles[0], p->alleles[1]);
    }
    else if (generation == 1)
    {
        printf("Parent (Generation %d): blood type %c%c\n", generation, p->alleles[0], p->alleles[1]);
    }
    else
    {
        printf("Grandparent (Generation %d): blood type %c%c\n", generation, p->alleles[0], p->alleles[1]);
    }

    // Print recursively
    print_family(p->parents[0], generation + 1);
    print_family(p->parents[1], generation + 1);
}

// Return a random blood type allele.
char random_allele(void)
{
    int r = rand() % 3;
    if (r == 0)
    {
        return 'A';
    }
    else if (r == 1)
    {
        return 'B';
    }
    else
    {
        return 'O';
    }
}
