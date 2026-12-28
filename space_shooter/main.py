import logging

from game.app import Game


def main():
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    Game().run()


if __name__ == "__main__":
    main()
