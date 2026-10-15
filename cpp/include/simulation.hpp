#pragma once

namespace modworkbench {
struct Attack {
    double damage;
    double cooldown;
    double cost;
    double stamina;
};
struct Result {
    unsigned attacks;
    double total_damage;
    double window_dps;
    double remaining_stamina;
};
Result simulate(const Attack& attack, double seconds, double regeneration);
}  // namespace modworkbench
