import { Plugin } from '@opencode-ai/plugin/tui';

export default Plugin.define({
  id: 'token-counter-plugin',
  setup: (context) => {
    // Register the view content using the correct V2 slot
    context.ui.slot.register({
      name: 'sidebar.content',
      render: () => 'Token Counter: 0',
    });

    // Register the command with a proper keymap layer
    context.keymap.layer(() => ({
      bindings: [
        {
          key: 'ctrl+alt+n',
          command: 'token.counter.show'
        }
      ],
      commands: {
        'token.counter.show': {
          title: 'Show Token Counter',
          onSelect: () => {
            context.ui.toast({ message: 'Token Counter Activated!' });
          }
        }
      }
    }));
  }
});
