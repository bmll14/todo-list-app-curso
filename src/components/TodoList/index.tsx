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
                        <span className="w-6 h-6 rounded-full hover:bg-[linear-gradient(to_right,hsl(192,100%,67%),hsl(280,87%,65%))] hover:p-px">
                            <button className={`w-full h-full border ${theme.todo.borderColor} rounded-full cursor-pointer ${theme.todo.bg}`}></button>
                        </span>
                        <p className={`${theme.todo.textColor}`}>{todo.text}</p>
                    </div>
                </li>
                ))}
            </ul>

            <div className={`text-sm flex justify-between p-4 ${theme.layout.textColor}`}>
                <p>{todos.length} items left</p>

                <div className="hidden sm:flex gap-4">
                    <button className={`cursor-pointer text-blue-500 ${theme.name === "dark" ? "hover:text-purple-100-hover" : "hover:text-navy-850"} `}>All</button>
                    <button className={`cursor-pointer ${theme.name === "dark" ? "hover:text-purple-100-hover" : "hover:text-navy-850"} `}>Active</button>
                    <button className={`cursor-pointer ${theme.name === "dark" ? "hover:text-purple-100-hover" : "hover:text-navy-850"} `}>Completed</button>
                </div>

                <button className={`cursor-pointer ${theme.name === "dark" ? "hover:text-purple-100-hover" : "hover:text-navy-850"} `}>Clear Completed</button>
            </div>
        </div>

            <div className={`flex justify-center gap-5 py-4 rounded-md mt-4 ${theme.todo.bg} ${theme.layout.textColor} sm:hidden`}>
                <button className="cursor-pointer text-blue-500">All</button>
                <button className={`cursor-pointer ${theme.name === "dark" ? "hover:text-purple-100-hover" : "hover:text-navy-850"} `}>Active</button>
                <button className={`cursor-pointer ${theme.name === "dark" ? "hover:text-purple-100-hover" : "hover:text-navy-850"} `}>Completed</button>
            </div>
        </>
    );
};

export default TodoList;