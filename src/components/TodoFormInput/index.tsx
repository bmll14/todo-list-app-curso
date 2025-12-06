import { useContext } from "react";
import { ThemeContext } from "../../contexts/ThemeContext";


const TodoFormInput = () => {
    const context = useContext(ThemeContext);
    if (!context) throw new Error('ThemeContext not found');
    const { theme } = context;

    return (
        <form className="relative mb-10">
        <span className={`absolute w-6 h-6 border ${theme.todo.borderColor} top-1/2 transform -translate-y-1/2 rounded-full left-6`}></span>

        <input
            type="text"
            placeholder="Create a new todo..."
            name="todo"
            className={`${theme.todo.bg} ${theme.todo.textColor} w-full rounded-md py-6 pl-16 outline-none text-lg`}
        />
        </form>
    );
};

export default TodoFormInput;
