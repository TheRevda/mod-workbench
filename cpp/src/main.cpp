#include "simulation.hpp"
#include <fstream>
#include <iomanip>
#include <iostream>
#include <set>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

double number(const std::string& text) {
    std::size_t consumed = 0;
    const double value = std::stod(text, &consumed);
    if (consumed != text.size()) throw std::invalid_argument("Trailing characters in number: " + text);
    return value;
}

int main(int argc, char** argv) {
    if (argc != 4) {
        std::cerr << "Usage: balance-sim input.csv seconds stamina_regen_per_second\n";
        return 2;
    }
    try {
        const double seconds = number(argv[2]);
        const double regeneration = number(argv[3]);
        std::ifstream file(argv[1]);
        if (!file) throw std::runtime_error("Cannot open input CSV.");
        std::string line;
        std::getline(file, line);
        if (!line.empty() && line.back() == '\r') line.pop_back();
        if (line != "creature,damage,cooldown,cost,stamina") throw std::runtime_error("Unexpected CSV header.");
        std::set<std::string> seen;
        // Validate every row before writing output, so failed runs never look complete.
        std::vector<std::pair<std::string, modworkbench::Result>> results;
        unsigned row = 1;
        while (std::getline(file, line)) {
            ++row;
            if (!line.empty() && line.back() == '\r') line.pop_back();
            if (line.empty()) continue;
            std::vector<std::string> cells;
            std::stringstream input(line);
            std::string cell;
            while (std::getline(input, cell, ',')) cells.push_back(cell);
            if (cells.size() != 5 || line.back() == ',') throw std::runtime_error("Expected five fields at row " + std::to_string(row));
            if (cells[0].empty() || cells[0].find_first_not_of("abcdefghijklmnopqrstuvwxyz0123456789_") != std::string::npos || !seen.insert(cells[0]).second)
                throw std::runtime_error("Invalid or duplicate creature key at row " + std::to_string(row));
            results.emplace_back(cells[0], modworkbench::simulate({number(cells[1]),number(cells[2]),number(cells[3]),number(cells[4])}, seconds, regeneration));
        }
        if (results.empty()) throw std::runtime_error("CSV has no creatures.");
        std::cout << "creature,attacks,total_damage,window_dps,remaining_stamina\n" << std::fixed << std::setprecision(3);
        for (const auto& entry : results) {
            const auto& result = entry.second;
            std::cout << entry.first << ',' << result.attacks << ',' << result.total_damage << ',' << result.window_dps << ',' << result.remaining_stamina << '\n';
        }
        return 0;
    } catch (const std::exception& error) {
        std::cerr << "error: " << error.what() << '\n';
        return 2;
    }
}
