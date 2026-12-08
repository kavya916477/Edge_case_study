import os
from edge_server import heat_index_f, heat_category

def main():
    assert heat_index_f(32, 60) > 80
    assert heat_category(85)[1] == "CAUTION"
    assert heat_category(95)[1] == "EXTREME_CAUTION"
    assert heat_category(105)[1] == "DANGER"
    assert heat_category(130)[1] == "EXTREME_DANGER"
    print("All checks passed.")

if __name__ == "__main__":
    main()
