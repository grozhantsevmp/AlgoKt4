import sys
import time
import random

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")


class InvestmentOptimizer:

    def max_profit_1d(
        self,
        stocks: list[tuple[int, int]],
        budget: int,
    ) -> tuple[int, list[int]]:
        n = len(stocks)
        dp = [0] * (budget + 1)

        for i, (cost, profit) in enumerate(stocks):
            for j in range(budget, cost - 1, -1):
                dp[j] = max(dp[j], dp[j - cost] + profit)

        selected: list[int] = []
        j = budget
        for i in range(n - 1, -1, -1):
            cost, profit = stocks[i]
            if j >= cost and dp[j] == dp[j - cost] + profit:
                selected.append(i)
                j -= cost
        selected.reverse()

        return dp[budget], selected

    def max_profit_2d(
        self,
        stocks: list[tuple[int, int]],
        bond_rate: float,
        total_budget: int,
        risk_limit: float,
    ) -> tuple[float, int, int]:
        max_stock_budget = int(total_budget * risk_limit)

        best_profit = 0.0
        best_stock_spend = 0
        best_bond_spend = total_budget

        for stock_budget in range(0, max_stock_budget + 1):
            bond_budget = total_budget - stock_budget
            stock_profit, _ = self.max_profit_1d(stocks, stock_budget)
            bond_profit = bond_budget * bond_rate
            total = stock_profit + bond_profit
            if total > best_profit:
                best_profit = total
                best_stock_spend = stock_budget
                best_bond_spend = bond_budget

        return best_profit, best_stock_spend, best_bond_spend

    def max_profit_3d(
        self,
        stocks: list[tuple[int, int, list[float]]],
        budget: int,
        horizon: int,
    ) -> tuple[float, list[int]]:
        n = len(stocks)
        dp = [[0.0] * (budget + 1) for _ in range(horizon + 1)]

        for t in range(1, horizon + 1):
            for i, (cost, base_profit, growth) in enumerate(stocks):
                profit_at_t = base_profit * (1 + growth[t - 1]) ** t
                for j in range(budget, cost - 1, -1):
                    val = dp[t][j - cost] + profit_at_t
                    if val > dp[t][j]:
                        dp[t][j] = val
                for j in range(budget + 1):
                    if dp[t - 1][j] > dp[t][j]:
                        dp[t][j] = dp[t - 1][j]

        best = dp[horizon][budget]

        selected: list[int] = []
        j = budget
        for t_check in range(horizon, 0, -1):
            for i in range(n - 1, -1, -1):
                cost, base_profit, growth = stocks[i]
                profit_at_t = base_profit * (1 + growth[t_check - 1]) ** t_check
                if j >= cost and abs(dp[t_check][j] - (dp[t_check][j - cost] + profit_at_t)) < 1e-9:
                    if i not in selected:
                        selected.append(i)
                    j -= cost
                    break

        selected.reverse()
        return best, selected

    def greedy_by_ratio(
        self,
        stocks: list[tuple[int, int]],
        budget: int,
    ) -> tuple[int, list[int]]:
        indexed = sorted(enumerate(stocks), key=lambda x: x[1][1] / x[1][0], reverse=True)
        remaining = budget
        profit = 0
        selected = []
        for i, (cost, p) in indexed:
            if cost <= remaining:
                remaining -= cost
                profit += p
                selected.append(i)
        return profit, sorted(selected)


def visualize(stocks: list[tuple[int, int]], budget: int) -> None:
    try:
        import matplotlib.pyplot as plt

        opt = InvestmentOptimizer()
        budgets = list(range(0, budget + 1, max(1, budget // 100)))
        dp_profits = [opt.max_profit_1d(stocks, b)[0] for b in budgets]
        greedy_profits = [opt.greedy_by_ratio(stocks, b)[0] for b in budgets]

        fig, axes = plt.subplots(1, 2, figsize=(13, 5))

        axes[0].plot(budgets, dp_profits, label="ДП (оптимум)", color="#3498db", linewidth=2)
        axes[0].plot(budgets, greedy_profits, label="Жадный", color="#e74c3c",
                     linewidth=1.5, linestyle="--")
        axes[0].set_title("Прибыль vs Бюджет")
        axes[0].set_xlabel("Бюджет")
        axes[0].set_ylabel("Прибыль")
        axes[0].legend()
        axes[0].grid(alpha=0.3)

        gap = [dp - gr for dp, gr in zip(dp_profits, greedy_profits)]
        axes[1].fill_between(budgets, gap, alpha=0.4, color="#9b59b6")
        axes[1].plot(budgets, gap, color="#9b59b6", linewidth=1.5)
        axes[1].set_title("Разрыв ДП − Жадный")
        axes[1].set_xlabel("Бюджет")
        axes[1].set_ylabel("Разница в прибыли")
        axes[1].grid(alpha=0.3)

        plt.tight_layout()
        plt.savefig("c:/Users/Administrator/Desktop/asd/kt4/profit_chart.png", dpi=120)
        plt.close()
        print("  График сохранён в kt4/profit_chart.png")
    except ImportError:
        print("  matplotlib не установлен — визуализация пропущена")


def demo_basic():
    print("=" * 60)
    print("ПРИМЕР ИЗ УСЛОВИЯ")
    print("=" * 60)

    stocks = [(100, 10), (200, 30), (150, 20)]
    budget = 300
    bond_rate = 0.05
    risk_limit = 0.5

    opt = InvestmentOptimizer()

    profit_1d, selected = opt.max_profit_1d(stocks, budget)
    print(f"Одномерное ДП:")
    print(f"  Выбранные акции (индексы): {selected}")
    print(f"  Состав: {[stocks[i] for i in selected]}")
    print(f"  Прибыль: {profit_1d}")

    profit_2d, s_amt, b_amt = opt.max_profit_2d(stocks, bond_rate, budget, risk_limit)
    print(f"\nДвумерное ДП:")
    print(f"  Вложено в акции:    {s_amt}")
    print(f"  Вложено в облигации:{b_amt}")
    print(f"  Суммарная прибыль:  {profit_2d:.2f}")


def demo_extended():
    print()
    print("=" * 60)
    print("РАСШИРЕННЫЙ ПОРТФЕЛЬ")
    print("=" * 60)

    stocks = [
        (50,  8),
        (120, 22),
        (80,  12),
        (200, 45),
        (60,  9),
        (170, 35),
        (90,  18),
        (30,  5),
    ]
    names = ["Alpha", "Beta", "Gamma", "Delta", "Epsilon", "Zeta", "Eta", "Theta"]
    budget = 400
    bond_rate = 0.04
    risk_limit = 0.6

    opt = InvestmentOptimizer()

    profit_dp, sel_dp = opt.max_profit_1d(stocks, budget)
    profit_gr, sel_gr = opt.greedy_by_ratio(stocks, budget)

    print(f"Бюджет: {budget}")
    print(f"\nДП (оптимум):")
    print(f"  Акции: {[names[i] for i in sel_dp]}")
    print(f"  Стоимость: {sum(stocks[i][0] for i in sel_dp)}")
    print(f"  Прибыль: {profit_dp}")

    print(f"\nЖадный (profit/cost):")
    print(f"  Акции: {[names[i] for i in sel_gr]}")
    print(f"  Стоимость: {sum(stocks[i][0] for i in sel_gr)}")
    print(f"  Прибыль: {profit_gr}")
    print(f"  Потери vs ДП: {profit_dp - profit_gr}")

    profit_2d, s_amt, b_amt = opt.max_profit_2d(stocks, bond_rate, budget, risk_limit)
    stock_profit, _ = opt.max_profit_1d(stocks, s_amt)
    bond_profit = b_amt * bond_rate
    print(f"\nДвумерное ДП (риск ≤ {int(risk_limit*100)}%):")
    print(f"  Акции: {s_amt}  → прибыль {stock_profit}")
    print(f"  Облигации: {b_amt}  → прибыль {bond_profit:.2f}")
    print(f"  Итого: {profit_2d:.2f}")


def demo_3d():
    print()
    print("=" * 60)
    print("ТРЁХМЕРНОЕ ДП (ВРЕМЕННОЙ ГОРИЗОНТ)")
    print("=" * 60)

    stocks_3d = [
        (50,  8, [0.05, 0.08, 0.10]),
        (120, 22, [0.03, 0.06, 0.12]),
        (80,  12, [0.07, 0.09, 0.11]),
        (200, 45, [0.02, 0.04, 0.08]),
    ]
    budget = 300
    names = ["Alpha", "Beta", "Gamma", "Delta"]

    opt = InvestmentOptimizer()

    for horizon in [1, 2, 3]:
        profit, selected = opt.max_profit_3d(stocks_3d, budget, horizon)
        print(f"  Горизонт {horizon} год(а): прибыль={profit:.2f}  "
              f"акции={[names[i] for i in selected]}")


def benchmark():
    print()
    print("=" * 60)
    print("ТЕСТ ПРОИЗВОДИТЕЛЬНОСТИ")
    print("=" * 60)

    rng = random.Random(42)

    for n, budget in [(20, 500), (50, 1000), (100, 2000)]:
        stocks = [(rng.randint(10, 100), rng.randint(5, 80)) for _ in range(n)]
        opt = InvestmentOptimizer()

        t0 = time.perf_counter()
        profit_dp, _ = opt.max_profit_1d(stocks, budget)
        td = time.perf_counter() - t0

        t1 = time.perf_counter()
        profit_gr, _ = opt.greedy_by_ratio(stocks, budget)
        tg = time.perf_counter() - t1

        print(f"  N={n:3d}, B={budget}: ДП={profit_dp:5d} ({td*1000:6.1f} мс) | "
              f"Жадный={profit_gr:5d} ({tg*1000:5.2f} мс) | "
              f"потери={profit_dp - profit_gr}")


if __name__ == "__main__":
    demo_basic()
    demo_extended()
    demo_3d()
    benchmark()

    stocks_vis = [(50, 8), (120, 22), (80, 12), (200, 45),
                  (60, 9), (170, 35), (90, 18), (30, 5)]
    visualize(stocks_vis, 500)
