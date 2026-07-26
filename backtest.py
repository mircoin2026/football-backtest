import pandas as pd
import glob

def run_backtest(file_path):
    print(f"\n--- Проверяем файл: {file_path} ---")
    try:
        df = pd.read_csv(file_path)
    except Exception as e:
        print(f"Не удалось прочитать файл: {e}")
        return

    total_signals = 0
    wins = 0
    
    for i in range(5, len(df)):
        match = df.iloc[i]
        
        # Проверяем наличие нужных колонок в файле
        if not all(col in df.columns for col in ['home_team', 'away_team', 'home_goals', 'away_goals', 'odd_k1', 'odd_k2']):
            print("Ошибка: в файле нет обязательных колонок (home_team, away_team, home_goals, away_goals, odd_k1, odd_k2)")
            return

        home = match['home_team']
        away = match['away_team']
        
        if match['odd_k1'] <= 2.00 or match['odd_k2'] <= 2.00:
            continue
            
        hist_h = df[((df['home_team'] == home) | (df['away_team'] == home)) & (df.index < i)]
        hist_a = df[((df['home_team'] == away) | (df['away_team'] == away)) & (df.index < i)]
        
        if len(hist_h) < 5 or len(hist_a) < 5:
            continue
            
        k1_3_in, k1_3_out = 0, 0
        k1_5_in, k1_5_out = 0, 0
        
        for _, row in hist_h.tail(5).reset_index().iterrows():
            idx = row['index']
            is_home = (df.loc[idx, 'home_team'] == home)
            goals_for = df.loc[idx, 'home_goals'] if is_home else df.loc[idx, 'away_goals']
            goals_ag = df.loc[idx, 'away_goals'] if is_home else df.loc[idx, 'home_goals']
            
            if row >= 2:
                k1_3_in += goals_for
                k1_3_out += goals_ag
            k1_5_in += goals_for
            k1_5_out += goals_ag
            
        k2_3_in, k2_3_out = 0, 0
        k2_5_in, k2_5_out = 0, 0
        
        for _, row in hist_a.tail(5).reset_index().iterrows():
            idx = row['index']
            is_home = (df.loc[idx, 'home_team'] == away)
            goals_for = df.loc[idx, 'home_goals'] if is_home else df.loc[idx, 'away_goals']
            goals_ag = df.loc[idx, 'away_goals'] if is_home else df.loc[idx, 'home_goals']
            
            if row >= 2:
                k2_3_in += goals_for
                k2_3_out += goals_ag
            k2_5_in += goals_for
            k2_5_out += goals_ag

        idx_k1_3 = k1_3_in - k1_3_out
        idx_k1_5 = k1_5_in - k1_5_out
        idx_k2_3 = k2_3_in - k2_3_out
        idx_k2_5 = k2_5_in - k2_5_out

        diff_depth3 = idx_k1_3 - idx_k2_3
        total_balance = diff_depth3 + (idx_k1_5 - idx_k2_5)

        if abs(total_balance) <= 2 and abs(diff_depth3) <= 1:
            total_signals += 1
            if match['home_goals'] == match['away_goals']:
                wins += 1

    print(f"Сигналов найдено: {total_signals}")
    if total_signals > 0:
        win_rate = (wins / total_signals) * 100
        print(f"Проходимость в этом файле: {win_rate:.2f}%")
    else:
        print("Сигналов по данной стратегии не найдено.")

# Автоматически находим все CSV файлы в репозитории
all_files = glob.glob('*.csv')
for file in all_files:
    run_backtest(file)
