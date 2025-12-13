import { useContext } from "react";
import { ThemeContext } from "../../contexts/ThemeContext";

interface TodoContainerProps {
    children: React.ReactNode;
}

export const TodoContainer = ({ children }: TodoContainerProps) => {
    const { theme } = useContext(ThemeContext)!;

    return (
        <main className={`h-screen ${theme.layout.bg}`}>
            <div className={`${theme.layout.heroClass} h-80 bg-cover bg-center`}>
                <div className="max-w-175 m-auto p-8">
                    {children}
                </div>
            </div>
        </main>
    );
};

export default TodoContainer;