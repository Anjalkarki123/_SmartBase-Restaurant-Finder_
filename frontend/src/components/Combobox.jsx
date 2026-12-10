import { useEffect, useId, useRef, useState } from 'react';

/*
 * A text box with a filtered list underneath ("type to filter").
 * Typing "th" shows only the options containing "th". Click an option,
 * or use the arrow keys and Enter, to choose it.
 *
 * value     the chosen option ('' if nothing valid is chosen yet)
 * onChange  called with the chosen option, or '' while the text matches no option
 */
function highlight(text, query) {
  if (!query) return text;
  const start = text.toLowerCase().indexOf(query.toLowerCase());
  if (start === -1) return text;
  return (
    <>
      {text.slice(0, start)}
      <mark>{text.slice(start, start + query.length)}</mark>
      {text.slice(start + query.length)}
    </>
  );
}

export default function Combobox({
  id, options, value, onChange, placeholder, disabled, inputRef, invalid, describedBy,
}) {
  const [text, setText] = useState(value);
  const [open, setOpen] = useState(false);
  const [active, setActive] = useState(-1);
  const lastSent = useRef(value);
  const listRef = useRef(null);
  const listId = `${useId()}-list`;

  // When the value changes from outside (Reset, switching tabs), show it in the box.
  useEffect(() => {
    if (value !== lastSent.current) {
      lastSent.current = value;
      setText(value);
    }
  }, [value]);

  const query = text.trim();
  const matches = query
    ? options.filter((option) => option.toLowerCase().includes(query.toLowerCase()))
    : options;

  // Keep the highlighted option visible when moving with the arrow keys.
  useEffect(() => {
    if (!open || active < 0 || !listRef.current) return;
    listRef.current.children[active]?.scrollIntoView({ block: 'nearest' });
  }, [active, open]);

  function send(next) {
    lastSent.current = next;
    onChange(next);
  }

  function choose(option) {
    setText(option);
    send(option);
    setOpen(false);
    setActive(-1);
  }

  function handleType(event) {
    const next = event.target.value;
    setText(next);
    setOpen(true);
    setActive(-1);
    const exact = options.find((option) => option.toLowerCase() === next.trim().toLowerCase());
    send(exact ?? '');
  }

  function handleKeyDown(event) {
    if (event.key === 'ArrowDown') {
      event.preventDefault();
      setOpen(true);
      setActive((i) => Math.min(i + 1, matches.length - 1));
    } else if (event.key === 'ArrowUp') {
      event.preventDefault();
      setActive((i) => Math.max(i - 1, 0));
    } else if (event.key === 'Enter' && open && active >= 0 && matches[active]) {
      event.preventDefault(); // choose the option instead of submitting the form
      choose(matches[active]);
    } else if (event.key === 'Escape') {
      setOpen(false);
      setActive(-1);
    }
  }

  return (
    <div className="combo">
      <input
        id={id}
        ref={inputRef}
        type="text"
        role="combobox"
        autoComplete="off"
        aria-autocomplete="list"
        aria-expanded={open}
        aria-controls={listId}
        aria-activedescendant={open && active >= 0 ? `${listId}-${active}` : undefined}
        aria-invalid={invalid ? 'true' : undefined}
        aria-describedby={describedBy}
        value={text}
        placeholder={placeholder}
        disabled={disabled}
        onChange={handleType}
        onKeyDown={handleKeyDown}
        onFocus={() => setOpen(true)}
        onBlur={() => setOpen(false)}
      />

      {open && !disabled && (
        <ul className="combo-list" role="listbox" id={listId} ref={listRef}>
          {matches.length === 0 ? (
            <li className="combo-empty">No matches for "{query}"</li>
          ) : (
            matches.map((option, index) => (
              <li
                key={option}
                id={`${listId}-${index}`}
                role="option"
                aria-selected={option === value}
                className={`combo-option ${index === active ? 'combo-option-active' : ''}`}
                onMouseDown={(event) => { event.preventDefault(); choose(option); }}
                onMouseEnter={() => setActive(index)}
              >
                {highlight(option, query)}
              </li>
            ))
          )}
        </ul>
      )}
    </div>
  );
}
