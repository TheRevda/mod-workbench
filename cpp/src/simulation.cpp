#include "simulation.hpp"
#include <algorithm>
#include <cmath>
#include <stdexcept>

namespace modworkbench {
Result simulate(const Attack& attack, double seconds, double regeneration) {
    for (const auto value : {attack.damage, attack.cooldown, attack.cost, attack.stamina, seconds, regeneration}) {
        if (!std::isfinite(value)) throw std::invalid_argument("All inputs must be finite.");
    }
    if (attack.damage < 0 || attack.cooldown < .01 || attack.cost < 0 || attack.stamina <= 0 ||
        attack.cost > attack.stamina || seconds <= 0 || seconds > 600 || regeneration < 0) {
        throw std::invalid_argument("Invalid stats: cooldown >= .01, duration (0,600], cost <= stamina, nonnegative damage/cost/regen.");
    }
    constexpr double epsilon = 1e-9;
    double time = 0;
    double stamina = attack.stamina;
    unsigned attacks = 0;
    while (time <= seconds + epsilon) {
        if (stamina + epsilon < attack.cost) {
            if (regeneration == 0) break;
            const double wait = (attack.cost - stamina) / regeneration;
            if (time + wait > seconds + epsilon) {
                stamina = std::min(attack.stamina, stamina + std::max(0.0, seconds-time)*regeneration);
                break;
            }
            stamina = attack.cost;
            time += wait;
        }
        stamina = std::max(0.0, stamina - attack.cost);
        ++attacks;
        const double step = std::min(attack.cooldown, std::max(0.0, seconds - time));
        stamina = std::min(attack.stamina, stamina + step * regeneration);
        time += attack.cooldown;
    }
    return {attacks, attack.damage * attacks, attack.damage * attacks / seconds, stamina};
}
}  // namespace modworkbench
