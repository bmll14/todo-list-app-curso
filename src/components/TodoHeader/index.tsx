import { ThemeContext } from '../../contexts/ThemeContext';
import { useContext } from 'react';

const TodoHeader = () => {
    const context = useContext(ThemeContext);
    if (!context) throw new Error('ThemeContext not found');
    const { theme, toggleTheme } = context;

    return (
        <header className="flex justify-between p-5 items-center mb-6">
            <h1 className="text-gray-50 text-4xl sm:text-[2.5rem] font-bold tracking-[1rem]">
                TODO
            </h1>

            <button className='cursor-pointer' onClick={toggleTheme}>
                <img className="w-8 h-8" src={theme.icon} alt="Alternar tema" />
            </button>
        </header>
    );
};

export default TodoHeader;