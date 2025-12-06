import { useContext } from "react";
import { ThemeContext } from "../../contexts/ThemeContext";

const todos = [
    { id: 1, text: "Todo 1", completed: true, },
    { id: 2, text: "Todo 2", completed: true, },
    { id: 3, text: "Todo 3", completed: true, }
]

const TodoList = () => {
    const context = useContext(ThemeContext);
    if (!context) throw new Error('ThemeContext not found');
    const { theme } = context;

    return (
        <>
        <div className={`${theme.todo.bg} rounded-md shadow-md`}>
            <ul>
                {todos.map((todo) => (
                <li key={todo.id} className={`p-6 border-b ${theme.todo.borderColor}`}>
                    <div className="flex items-center gap-4">
                    <button className={`w-6 h-6 border ${theme.todo.borderColor} rounded-full cursor-pointer`}></button>
                    <p className={`${theme.todo.textColor}`}>{todo.text}</p>
                    </div>
                </li>
                ))}
            </ul>

            <div className={`text-sm flex justify-between p-4 ${theme.layout.textColor}`}>
                <p>{todos.length} items left</p>

                <div className="hidden sm:flex gap-4">
                    <button className="text-blue-500">All</button>
                    <button>Active</button>
                    <button>Completed</button>
                </div>

                <button>Clear Selected</button>
            </div>
        </div>

            <div className={`flex justify-center gap-5 py-4 rounded-md mt-4 ${theme.todo.bg} ${theme.layout.textColor} sm:hidden`}>
                <button className="text-blue-500">All</button>
                <button>Active</button>
                <button>Completed</button>
            </div>
        </>
    );
};

export default TodoList;