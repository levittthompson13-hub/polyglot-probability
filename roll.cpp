#include <iostream>
#include <cstdlib>
#include <ctime>

int main(int argc, char* argv[]) {
    // Return error if Python didn't send a target decimal probability argument
    if (argc < 2) {
        return 2; 
    }

    // Convert string argument (e.g., "0.35") into a floating-point number
    double success_chance = std::atof(argv[1]);

    // Seed the random number engine with the current system time
    std::srand(std::time(0));
    
    // Generate a value between 0.0 and 1.0
    double roll = (double)std::rand() / RAND_MAX;

    // Output the raw decimal number to stdout for Python to collect
    std::cout << roll << std::endl;

    // Exit code 0 means user rolled within range (Success), exit code 1 means failure
    if (roll <= success_chance) {
        return 0; 
    } else {
        return 1; 
    }
}
