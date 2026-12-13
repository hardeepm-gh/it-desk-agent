import os
def get_device_adapter():
    from adapters.device.base import BaseDeviceAdapter
    return BaseDeviceAdapter()  # TODO: select printer/wifi/account/mock by config
