// Host-only entry points. Actual deep sleep reboots the MCU on wake.
constexpr int ESP_GPIO_WAKEUP_GPIO_HIGH = 1, ESP_OK = 0;
bool slept = false;
int esp_deep_sleep_enable_gpio_wakeup(uint64_t mask, int level) {
    assert(mask == (1ULL << 4) && level == ESP_GPIO_WAKEUP_GPIO_HIGH);
    return ESP_OK;
}
void esp_deep_sleep_start() { slept = true; }
