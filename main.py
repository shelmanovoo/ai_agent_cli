# Точка входа приложения

from agent.agent import Agent


def main():

    agent = Agent()

    task = input("Введите задачу: ")

    agent.run(task)


if __name__ == "__main__":
    main()