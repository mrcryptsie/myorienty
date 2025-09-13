import importlib

def run_seeders():
    seeders = [
        'flush_data',
        'seedcoef',
        'seeddiplome',
        'seed',
        'add_localisation',
    ]
    for seeder in seeders:
        try:
            print(f"Running seeder: {seeder}")
            module = importlib.import_module(f'commands.{seeder}')
            if hasattr(module, 'main'):
                module.main()
            else:
                print(f"Seeder {seeder} does not have a main() function.")
        except Exception as e:
            print(f"Error running {seeder}: {e}")
            break
    else:
        print("All seeders ran successfully.")

if __name__ == "__main__":
    run_seeders()