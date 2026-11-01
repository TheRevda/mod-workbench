#include "simulation.hpp"
#include <cmath>
#include <iostream>
#include <limits>
#include <stdexcept>

void require(bool value, const char* message) {
    if (!value) throw std::runtime_error(message);
}

int main() {
    try {
        using modworkbench::simulate;
        const auto free = simulate({10,1,0,100},10,0);
        require(free.attacks==11, "Attack at t=0 and the window endpoint must be counted.");
        const auto limited = simulate({10,1,25,100},10,0);
        require(limited.attacks==4, "Empty stamina with no regen must stop attacks.");
        const auto regen = simulate({10,1,25,100},10,10);
        require(regen.attacks>limited.attacks, "Regen should permit more attacks.");
        require(regen.remaining_stamina>=0 && regen.remaining_stamina<=100, "Stamina must stay in range.");
        const auto tail = simulate({10,1,100,100},10,1);
        require(std::abs(tail.remaining_stamina-10)<1e-6, "Regen must continue to the window end when no further attack is affordable.");
        bool rejected=false;
        try { simulate({10,0,1,100},10,0); } catch(const std::invalid_argument&) { rejected=true; }
        require(rejected, "Zero cooldown must be rejected.");
        rejected=false;
        try { simulate({std::numeric_limits<double>::infinity(),1,1,100},10,0); } catch(const std::invalid_argument&) { rejected=true; }
        require(rejected, "Non-finite inputs must be rejected.");
        std::cout << "PASS: endpoint, stamina depletion, regeneration, bounds, invalid inputs\n";
        return 0;
    } catch(const std::exception& error) {
        std::cerr << error.what() << '\n'; return 1;
    }
}
