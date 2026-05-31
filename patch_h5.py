import h5py
import json

def patch_model():
    path = 'model/vgg16_malignant_benign.h5'
    try:
        with h5py.File(path, 'r+') as f:
            if 'model_config' in f.attrs:
                config_str = f.attrs['model_config']
                if isinstance(config_str, bytes):
                    config_str = config_str.decode('utf-8')
                config = json.loads(config_str)
                changed = False
                
                # Check standard sequential/functional format
                if 'layers' in config['config']:
                    layers = config['config']['layers']
                else:
                    layers = [config['config']]

                for layer in layers:
                    if layer.get('class_name') == 'InputLayer':
                        layer_config = layer.get('config', {})
                        if 'batch_shape' in layer_config:
                            layer_config['batch_input_shape'] = layer_config.pop('batch_shape')
                            changed = True
                        if 'optional' in layer_config:
                            del layer_config['optional']
                            changed = True
                
                if changed:
                    print("Patching model config...")
                    f.attrs['model_config'] = json.dumps(config).encode('utf-8')
                    print("Successfully patched H5 file for Keras 2 compatibility.")
                else:
                    print("No patching needed.")
            else:
                print("No model_config found in H5 attrs.")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    patch_model()
